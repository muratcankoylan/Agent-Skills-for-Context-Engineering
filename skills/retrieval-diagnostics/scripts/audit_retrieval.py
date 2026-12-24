"""Locate loss of annotated support in a narrowing retrieval trace.

Run with --example to print synthetic JSONL inputs. Supply a file or - for stdin.
Every case needs support alternatives, six stage snapshots and an independent
answer grade. See references/trace-format.md for the evidence ID contract.
"""

import argparse
import json
import sys
from pathlib import Path


STAGES = ("source", "eligible", "indexed", "retrieved", "packed", "rendered")


def _identifier(value):
    return isinstance(value, str) and value and value == value.strip() and value.isprintable()


def _ids(items, field):
    if not isinstance(items, list) or not all(_identifier(item) for item in items):
        raise ValueError(f"{field} must contain only nonblank, unpadded string IDs")
    result = frozenset(items)
    if len(result) != len(items):
        raise ValueError(f"duplicate evidence ID in {field}")
    return result


def _alternatives(value):
    if value is None:
        return None
    if not isinstance(value, list) or not value:
        raise ValueError("support must be null or a nonempty list of evidence sets")
    paths = [_ids(items, "support") for items in value]
    if not all(paths) or len(set(paths)) != len(paths):
        raise ValueError("support alternatives must be nonempty and distinct")
    return paths


def audit(row: dict) -> dict:
    """Audit presence of reviewed evidence. No inference about meaning or cause."""
    if not isinstance(row, dict) or row.keys() != {"case", "support", "answer", *STAGES}:
        raise ValueError("expected case, support, answer and " + ", ".join(STAGES))
    if not _identifier(row["case"]):
        raise ValueError("invalid case ID")
    if row["answer"] not in ("correct", "incorrect", "abstained", None):
        raise ValueError("answer must be correct, incorrect, abstained or null")
    paths = _alternatives(row["support"])
    stages = {name: None if row[name] is None else _ids(row[name], name) for name in STAGES}
    coverage = {}
    added_at = []
    previous = None
    for name, observed in stages.items():
        coverage[name] = "unknown"
        if observed is None:
            continue
        # A new source, fallback or restored span breaks the single-pass assumption.
        if previous is not None and observed - previous:
            added_at.append(name)
        previous = observed
        if paths is not None:
            coverage[name] = "complete" if any(path <= observed for path in paths) else "incomplete"

    # Inspect distractors too. A policy breach is relevant even on a correct answer.
    eligible = stages["eligible"]
    downstream = [stages[name] for name in STAGES[2:]]
    if eligible is not None and any(ids is not None and ids - eligible for ids in downstream):
        scope = "violation"
    elif eligible is None or None in downstream:
        scope = "unknown"
    else:
        scope = "within"

    gap = "unknown"
    missing = None
    if not added_at:
        if coverage["rendered"] == "complete":
            gap = None
        for index, name in enumerate(STAGES):
            if coverage[name] != "incomplete":
                continue
            if index == 0:
                gap = name
            elif coverage[STAGES[index - 1]] == "complete":
                gap = name
                before = stages[STAGES[index - 1]]
                if index >= 2 and eligible is not None:
                    # Report only paths that were intact at this boundary.
                    missing = [
                        sorted(path - stages[name]) if path <= before and path <= eligible else None
                        for path in paths
                    ]
            break

    return {
        "case": row["case"], "answer": row["answer"], "coverage": coverage,
        "first_gap": gap, "missing": missing, "scope": scope, "added_at": added_at,
    }


def _distinct_keys(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("duplicate JSON key")
    return fields


def reports(lines):
    """Validate the whole batch before emitting any results."""
    results, seen = [], set()
    for number, line in enumerate(lines, 1):
        try:
            result = audit(json.loads(line, object_pairs_hook=_distinct_keys))
            if result["case"] in seen:
                raise ValueError("duplicate case ID")
        except (ValueError, RecursionError) as exc:
            raise ValueError(f"line {number}: {exc}") from exc
        results.append(result)
        seen.add(result["case"])
    if not results:
        raise ValueError("no cases supplied")
    return results


def examples():
    chain = ["job", "manifest", "exception"]
    all_ids = [*chain, "receipt"]
    trace = {
        "case": "lost-exception", "support": [chain, ["receipt"]], "answer": "correct",
        "source": all_ids, "eligible": all_ids, "indexed": all_ids,
        "retrieved": chain, "packed": chain[:2], "rendered": chain[:2],
    }
    yield trace
    yield {**trace, "case": "missing-log", "packed": None, "answer": "abstained"}
    yield {**trace, "case": "direct-proof", "retrieved": ["receipt"],
           "packed": ["receipt"], "rendered": ["receipt"], "answer": "incorrect"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    inputs = parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument("--example", action="store_true", help="print example inputs and exit")
    inputs.add_argument("trace", nargs="?", help="JSONL trace file or - for stdin")
    args = parser.parse_args()
    try:
        if args.example:
            rows = examples()
        elif args.trace == "-":
            rows = reports(sys.stdin)
        else:
            with Path(args.trace).open(encoding="utf-8") as stream:
                rows = reports(stream)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    for row in rows:
        print(json.dumps(row))


if __name__ == "__main__":
    main()
