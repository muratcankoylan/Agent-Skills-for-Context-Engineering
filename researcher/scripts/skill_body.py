"""Publication conventions. An entrypoint must work when installed on its own."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote, urlsplit

from skill_frontmatter import split_frontmatter


@dataclass(frozen=True)
class Body:
    headings: list[str]
    paragraphs: list[str]
    local_links: list[str]
    external_links: list[str]

    def issues(self) -> list[str]:
        issues = []
        if not self.paragraphs:
            issues.append("missing instructions outside headings and code blocks")
        if any(" ".join(h.casefold().split()).rstrip(":") == "when to activate" for h in self.headings):
            issues.append("move When to Activate guidance to the frontmatter description")
        return issues


def parse_body(text: str) -> Body:
    """Keep the rendered structure. Skill authors choose headings to fit the task."""
    from markdown_it import MarkdownIt

    _, body = split_frontmatter(text)
    tokens = MarkdownIt().enable("table").parse(body)
    headings, paragraphs, local, external = [], [], [], []
    for i, block in enumerate(tokens):
        if block.type != "inline":
            continue
        children = block.children or ()
        visible = "".join(part.content for part in children
                          if part.type in ("text", "code_inline", "softbreak", "hardbreak")).strip()
        if tokens[i - 1].type == "heading_open":
            headings.append(visible)
        elif visible:
            paragraphs.append(block.content)
        for inline in children:
            if inline.type not in ("link_open", "image"):
                continue
            url = inline.attrGet("href" if inline.type == "link_open" else "src")
            if not url or url.startswith("#"):
                continue
            target = urlsplit(url)
            if target.scheme in ("http", "https"):
                external.append(url)
            elif not target.scheme:
                local.append(unquote(target.path) if not target.netloc else url)
    return Body(headings, paragraphs, local, external)


def resource_issues(directory: Path, links: list[str]) -> tuple[list[str], list[str]]:
    """Check the installed package, including paths that resolve through symlinks."""
    root = directory.resolve()
    linked = set()
    broken = []
    for raw in links:
        try:
            path = (root / raw).resolve(strict=True)
            if not raw or Path(raw).is_absolute() or not path.is_relative_to(root) or not path.is_file():
                broken.append(raw)
            else:
                linked.add(path)
        except (OSError, RuntimeError, ValueError):
            broken.append(raw)
    resources = [*root.glob("references/*.md"), *root.glob("scripts/*.py")]
    unlinked = sorted(str(p.relative_to(root)) for p in resources if p.name != "__init__.py" and p.resolve() not in linked)
    return broken, unlinked
