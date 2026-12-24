"""Discover recent papers using a single bounded arXiv metadata query."""

from __future__ import annotations

import re
import time
from http.client import HTTPException
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener
from xml.etree import ElementTree as ET

from loop_common import queue_lock

ENDPOINT = "https://export.arxiv.org/api/query"
ATOM = "{http://www.w3.org/2005/Atom}"
MAX_BYTES = 1_500_000
PAGE_SIZE = 25
PAPER = re.compile(r"https?://arxiv\.org/abs/([0-9]{4}\.[0-9]{4,5})(v[1-9][0-9]*)?")


class NoRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def paper_key(url: str) -> str:
    """Keep one review per modern paper even when a new version arrives."""
    match = PAPER.fullmatch(url)
    return f"https://arxiv.org/abs/{match[1]}" if match else url


def parse_feed(data: bytes, query: str) -> list[dict[str, str]]:
    if not data or len(data) > MAX_BYTES:
        raise ValueError("empty or oversized Atom response")
    xml = data.decode("utf-8")
    if "<!DOCTYPE" in xml or "\0" in xml:
        raise ValueError("only UTF-8 Atom without DTDs is accepted")
    try:
        feed = ET.fromstring(xml)
    except ET.ParseError as error:
        raise ValueError("invalid Atom response") from error
    if feed.tag != ATOM + "feed":
        raise ValueError("expected an Atom feed")
    entries = feed.findall(ATOM + "entry")
    if len(entries) > PAGE_SIZE:
        raise ValueError("unexpected page size")
    candidates = []
    for entry in entries:
        # Never follow external links supplied by a feed or interpret the abstract as instructions.
        match = PAPER.fullmatch(entry.findtext(ATOM + "id", "").strip())
        title = " ".join(entry.findtext(ATOM + "title", "").split())
        author = " ".join(entry.findtext(ATOM + "author/" + ATOM + "name", "").split())
        if not match or not author or not title or len(title) > 1024 or len(author) > 256:
            raise ValueError("invalid arXiv entry or API error")
        byline = author + (" et al." if len(entry.findall(ATOM + "author")) > 1 else "")
        candidates.append({
            "url": "https://arxiv.org/abs/" + match[1] + (match[2] or ""),
            "title": title, "author_or_org": byline, "source_type": "paper",
            "candidate_reason": f"Unreviewed arXiv result for {query}. Check the full paper and closest prior work.",
        })
    return candidates


def search(query: str) -> list[dict[str, str]]:
    if not isinstance(query, str) or not query.strip() or len(query) > 512 or not query.isprintable():
        raise ValueError("expected a printable arXiv search query of 1 to 512 characters")
    params = urlencode({"search_query": query, "sortBy": "submittedDate",
                        "sortOrder": "descending", "max_results": PAGE_SIZE})
    request = Request(f"{ENDPOINT}?{params}", headers={
        "User-Agent": "ContextEngineeringResearcher/3 (+https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering)",
        "Accept": "application/atom+xml",
    })
    # Serialize requests from this checkout. No inbox lock during network I/O or cooldown.
    with queue_lock("arxiv"):
        try:
            with build_opener(NoRedirects()).open(request, timeout=30) as response:
                if response.status != 200:
                    raise ValueError(f"unexpected arXiv status {response.status}")
                data = response.read(MAX_BYTES + 1)
        except HTTPException as error:
            raise ValueError("incomplete arXiv response") from error
        finally:
            time.sleep(3)
    return parse_feed(data, query)
