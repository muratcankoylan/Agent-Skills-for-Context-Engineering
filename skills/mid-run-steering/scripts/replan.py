"""Classify existing work after an operator update. Offline, no side effects.

Use --example to print the input for the built-in scenario. Supply one JSON
snapshot as a positional argument to check your own dependency graph.
"""

import argparse
from graphlib import TopologicalSorter
import json
from pathlib import Path


EXAMPLE = {
    "revision": "r2",
    "cancelled": False,
    "inputs": {"source": "same", "cohort": "changed", "publish": "changed"},
    "work": {
        "archive": {"state": "done", "needs": ["source"]},
        "table": {"state": "done", "needs": ["archive", "cohort"]},
        "chart": {"state": "active", "needs": ["table"]},
        "post": {"state": "pending", "needs": ["table", "publish"]},
        "mail": {"state": "sent", "needs": ["table", "publish"]},
    },
}

# A dispatch cannot be recalled by invalidating its inputs.
DECISIONS = {
    "done": {"same": "reuse", "unknown": "hold", "changed": "invalidate"},
    "active": {"same": "continue", "unknown": "hold", "changed": "stop"},
    "pending": {"same": "recheck", "unknown": "hold", "changed": "stop"},
    "sent": {"same": "reconcile", "unknown": "reconcile", "changed": "reconcile"},
    "committed": {"same": "record", "unknown": "flag", "changed": "flag"},
}


def identifier(value):
    return isinstance(value, str) and value and value.strip() == value and value.isprintable()


def validate(snapshot):
    if not isinstance(snapshot, dict) or snapshot.keys() != {"revision", "cancelled", "inputs", "work"}:
        raise ValueError("expected revision, cancelled, inputs and work")
    if not identifier(snapshot["revision"]) or type(snapshot["cancelled"]) is not bool:
        raise ValueError("expected a revision ID and a boolean cancelled flag")
    inputs, work = snapshot["inputs"], snapshot["work"]
    if not all(isinstance(group, dict) and group for group in (inputs, work)):
        raise ValueError("inputs and work must be nonempty objects")
    names = inputs.keys() | work.keys()
    if inputs.keys() & work.keys() or not all(map(identifier, names)):
        raise ValueError("input and work IDs must be distinct nonblank identifiers")
    if any(status not in ("same", "changed", "unknown") for status in inputs.values()):
        raise ValueError("expected same, changed or unknown for each input")
    for name, item in work.items():
        if not isinstance(item, dict) or item.keys() != {"needs", "state"}:
            raise ValueError(f"{name} requires exactly needs and state")
        if not isinstance(item["state"], str) or item["state"] not in DECISIONS:
            raise ValueError(f"invalid work state for {name}")
        needs = item["needs"]
        if not isinstance(needs, list) or not needs or not all(map(identifier, needs)):
            raise ValueError(f"{name} requires a nonempty list of dependencies")
        if len(needs) != len(set(needs)) or set(needs) - names:
            raise ValueError(f"duplicate or undefined dependency for {name}")


def replan(snapshot):
    """Propagate changes first, then uncertainties, across the old work graph."""
    validate(snapshot)
    work = snapshot["work"]
    status = snapshot["inputs"].copy()
    graph = {name: item["needs"] for name, item in work.items()}
    decisions = {}
    for name in TopologicalSorter(graph).static_order():
        if name not in work:
            continue
        parents = {status[p] for p in graph[name]}
        if snapshot["cancelled"] or "changed" in parents:
            impact = "changed"
        elif "unknown" in parents:
            impact = "unknown"
        else:
            impact = "same"
        state = work[name]["state"]
        decisions[name] = DECISIONS[state][impact]
        # Only verified results and receipts can satisfy a downstream requirement.
        if impact == "same" and state not in ("done", "committed"):
            impact = "unknown"
        status[name] = impact
    return {"revision": snapshot["revision"], "decisions": decisions}


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--example", action="store_true", help="print the sample input")
    mode.add_argument("snapshot", type=Path, nargs="?")
    args = parser.parse_args()
    try:
        snapshot = EXAMPLE
        if args.snapshot:
            snapshot = json.loads(
                args.snapshot.read_text(encoding="utf-8"), object_pairs_hook=unique_keys
            )
        result = EXAMPLE if args.example else replan(snapshot)
    except (OSError, ValueError, RecursionError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
