#!/usr/bin/env python3
"""Check publication invariants. This report does not estimate skill effectiveness."""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request
from collections import Counter
from pathlib import Path

from skill_body import parse_body, resource_issues
from skill_frontmatter import parse_frontmatter

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT = ROOT / "researcher/reports/skill-health.json"
HISTORY_FILE = ROOT / "researcher/reports/skill-health-history.jsonl"
CLAIM_ID = re.compile(r"\bclaim-[a-z0-9]+(?:-[a-z0-9]+)*\b")


def records(path: str):
    with (ROOT / "researcher" / path).open(encoding="utf-8") as stream:
        for line in stream:
            if line.strip():
                yield json.loads(line)


def check_url(url: str, timeout: float) -> dict:
    request = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "skill-health/1"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return {"url": url, "status": response.status}
    except (OSError, ValueError) as exc:
        return {"url": url, "error": str(exc)}


def evaluate_skill(directory: Path, known_claims: set[str], mechanisms: Counter, cases: Counter,
                   check_urls: bool = False, timeout: float = 10.0) -> dict:
    path = directory / "SKILL.md"
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    name = directory.name
    metadata, issues = parse_frontmatter(text)
    if metadata.get("name") != name:
        issues.append("name must match directory")
    description = str(metadata.get("description", ""))
    if not description or len(description) > 1024:
        issues.append("missing or oversized description")
    if len(text.splitlines()) > 500:
        issues.append("entrypoint exceeds 500 lines")
    body = parse_body(text)
    issues.extend(body.issues())
    broken, unlinked = resource_issues(directory, body.local_links)
    issues.extend(f"broken or nonportable link: {target}" for target in broken)
    issues.extend(f"unlinked resource: {target}" for target in unlinked)
    claim_ids = set(CLAIM_ID.findall(text))
    for reference in directory.glob("references/*.md"):
        claim_ids.update(CLAIM_ID.findall(reference.read_text(encoding="utf-8")))
    issues.extend(f"unknown claim: {cid}" for cid in sorted(claim_ids - known_claims))
    if not cases[name]:
        issues.append("missing primary activation case")
    return {
        "name": name, "line_count": len(text.splitlines()), "word_count": len(text.split()),
        "description_chars": len(description), "internal_links_total": len(body.local_links),
        "internal_links_resolved": len(body.local_links) - len(broken),
        "external_link_count": len(body.external_links),
        "external_link_results": [check_url(url, timeout) for url in body.external_links] if check_urls else [],
        "claim_ids_referenced": sorted(claim_ids), "mechanism_count": mechanisms[name],
        "activation_case_count": cases[name], "flagged": bool(issues), "issues": issues,
    }


def build_report(check_urls: bool, url_timeout: float) -> dict:
    claims = {item["claim_id"] for item in records("claims/index.jsonl")}
    mechanisms = Counter(item["owning_skill"] for item in records("mechanisms/registry.jsonl"))
    cases = Counter(item["expected_primary_skill"] for item in records("fixtures/activation-cases.jsonl"))
    skills = [evaluate_skill(directory, claims, mechanisms, cases, check_urls, url_timeout)
              for directory in sorted((ROOT / "skills").iterdir()) if directory.is_dir()]
    flagged = sum(item["flagged"] for item in skills)
    return {
        "format_version": 2, "ok": bool(skills) and not flagged,
        "summary": {"skill_count": len(skills), "flagged": flagged,
                    "entrypoint_words": sum(item["word_count"] for item in skills),
                    "local_links": sum(item["internal_links_total"] for item in skills),
                    "without_accepted_mechanism": [item["name"] for item in skills if not item["mechanism_count"]]},
        "skills": skills,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--check-urls", action="store_true", help="advisory HEAD requests to external links")
    parser.add_argument("--url-timeout", type=float, default=10.0)
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--no-history", action="store_true")
    args = parser.parse_args()

    report = build_report(args.check_urls, args.url_timeout)
    from build_inventory import atomic_write_text
    payload = json.dumps(report, indent=2)
    atomic_write_text(args.output, payload + "\n")
    if not args.no_history:
        from loop_common import append_jsonl
        append_jsonl(HISTORY_FILE, {k: v for k, v in report.items() if k != "skills"})
    if args.json:
        print(payload)
    else:
        print("Skill package checks:", report["summary"])
        for record in report["skills"]:
            for issue in record["issues"]:
                print(f"{record['name']}: {issue}")
    return int(args.strict and not report["ok"])


if __name__ == "__main__":
    sys.exit(main())
