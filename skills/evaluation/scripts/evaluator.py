"""Grade captured text responses to exact-answer tasks, offline.

Run with a reference JSONL file (id, expected) and a separate captured JSONL
file (id, output). No model is invoked. No input or output text is logged.
"""

import argparse
import json
import sys
from pathlib import Path


def unique_fields(pairs: list[tuple[str, object]]) -> dict[str, object]:
    fields = {}
    for key, value in pairs:
        if key in fields:
            raise ValueError("duplicate field")
        fields[key] = value
    return fields


def read_records(path: Path, field: str) -> dict[str, str]:
    records = {}
    with path.open(encoding="utf-8") as lines:
        for number, line in enumerate(lines, 1):
            try:
                row = json.loads(line, object_pairs_hook=unique_fields)
            except (ValueError, RecursionError) as exc:
                raise ValueError(f"{path}:{number} invalid JSON record") from exc
            if (
                not isinstance(row, dict)
                or set(row) != {"id", field}
                or not isinstance(row["id"], str)
                or not row["id"].strip()
                or row["id"] in records
                or not isinstance(row[field], str)
                or (field == "expected" and not row[field].strip())
            ):
                raise ValueError(f"{path}:{number} expected unique id and valid {field} text")
            records[row["id"]] = row[field]
    return records


def grade(references: Path, captures: Path) -> dict:
    expected = read_records(references, "expected")
    outputs = read_records(captures, "output")
    if not expected:
        raise ValueError("empty reference set")
    if outputs.keys() - expected.keys():
        raise ValueError("capture contains IDs outside the reference set")

    results = {}
    for item, answer in expected.items():
        if item not in outputs:
            results[item] = "missing"
        elif not outputs[item].strip():
            results[item] = "blank"
        else:
            results[item] = "pass" if outputs[item] == answer else "mismatch"

    passed = sum(result == "pass" for result in results.values())
    return {"total": len(expected), "passed": passed, "by_id": results}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("references", type=Path)
    parser.add_argument("captures", type=Path)
    args = parser.parse_args()
    try:
        report = grade(args.references, args.captures)
    except (OSError, ValueError) as exc:
        print(f"Cannot grade: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(report, sort_keys=True))
    return 0 if report["passed"] == report["total"] else 1


if __name__ == "__main__":
    sys.exit(main())
