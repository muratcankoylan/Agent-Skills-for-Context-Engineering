#!/usr/bin/env python3
"""Compare structural evidence without selecting a winner by length or formatting."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from skill_body import parse_body
from skill_frontmatter import parse_frontmatter


def candidate_metrics(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    metadata, issues = parse_frontmatter(text)
    body = parse_body(text)
    return {
        "path": str(path), "name": metadata.get("name"), "frontmatter_issues": issues,
        "line_count": len(text.splitlines()), "word_count": len(text.split()),
        "description": metadata.get("description"), "sections": body.headings,
        "body_issues": body.issues(), "local_links": sorted(body.local_links),
    }


def compare(a: Path, b: Path) -> dict:
    left, right = candidate_metrics(a), candidate_metrics(b)
    return {
        "candidate_a": left, "candidate_b": right,
        "description_changed": left["description"] != right["description"],
        "word_delta": right["word_count"] - left["word_count"],
        "deterministic_recommendation": "human_review",
        "note": "Review matched outcomes and traces with researcher/rubrics/pairwise-skill-revision.md.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate_a", type=Path)
    parser.add_argument("candidate_b", type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    result = compare(args.candidate_a, args.candidate_b)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        for label in ("candidate_a", "candidate_b"):
            row = result[label]
            print(label, row["name"], row["word_count"], "words", row["frontmatter_issues"], row["body_issues"])
        print("Description changed:", result["description_changed"])
        print(result["note"])


if __name__ == "__main__":
    main()
