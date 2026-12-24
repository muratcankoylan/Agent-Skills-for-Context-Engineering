"""Summarize one matched contrast from independently graded replay observations.

Supply one JSONL row per planned repetition, including clean control cases.
Example (synthetic, shown as one line):

{"case":"flag","repeat":1,"baseline":{"answer":false,"source":true,"state":null},"variant":{"answer":true,"source":true,"state":null}}

Use opaque case IDs and positive integer repeat IDs. Pair replays of the same
case under the same model, tools and grader with only the intended change.
Each check records whether the answer, source support or resulting state was
correct. Use null for an unobserved check or an entire missing arm. A known
failure is false. Missing arms are listed separately from paired counts.

This replaces the simulated attention, poisoning and health APIs. It cannot
verify matching, infer a cause, establish significance or approve a repair.
"""

import argparse
import json
from collections import Counter
from collections.abc import Iterable
from pathlib import Path


CHECKS = ("answer", "source", "state")
TRANSITIONS = {
    (False, True): "gain",
    (True, False): "regression",
    (False, False): "both_failed",
    (True, True): "both_passed",
}


def _unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("duplicate JSON key")
    return fields


def summarize(rows: Iterable[dict]) -> dict:
    """Count transitions within each case. Never pool repetitions across cases."""
    seen = set()
    cases = {}
    for line, row in enumerate(rows, 1):
        if not isinstance(row, dict) or row.keys() != {"case", "repeat", "baseline", "variant"}:
            raise ValueError(f"row {line}: expected case, repeat, baseline and variant")
        case, repeat = row["case"], row["repeat"]
        if not isinstance(case, str) or not case.strip() or type(repeat) is not int or repeat < 1:
            raise ValueError(f"row {line}: invalid case or repeat")
        if (case, repeat) in seen:
            raise ValueError(f"row {line}: duplicate case and repeat")
        seen.add((case, repeat))

        result = cases.setdefault(case, {
            "planned": 0, "paired": 0, "missing": {"baseline": [], "variant": []},
            "checks": {key: Counter() for key in CHECKS},
        })
        result["planned"] += 1
        for arm in ("baseline", "variant"):
            values = row[arm]
            if values is None:
                result["missing"][arm].append(repeat)
            elif (not isinstance(values, dict) or values.keys() != set(CHECKS)
                  or any(v is not None and not isinstance(v, bool) for v in values.values())):
                raise ValueError(f"row {line}: invalid {arm} checks")
        if row["baseline"] is None or row["variant"] is None:
            continue

        result["paired"] += 1
        for key in CHECKS:
            pair = row["baseline"][key], row["variant"][key]
            result["checks"][key][TRANSITIONS.get(pair, "unknown")] += 1
    if not cases:
        raise ValueError("no replay observations supplied")
    return cases


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("observations", type=Path)
    args = parser.parse_args()
    try:
        with args.observations.open(encoding="utf-8") as source:
            report = summarize(json.loads(line, object_pairs_hook=_unique_fields) for line in source)
    except (OSError, ValueError, RecursionError) as error:
        parser.error(str(error))
    print(json.dumps(report, sort_keys=True, indent=2))
