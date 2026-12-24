"""Grade a captured answer against trusted task data from outside the agent workspace."""

import json
import sys
from pathlib import Path


def unique_fields(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def read_answer(task_dir: Path) -> str:
    for seed in (task_dir / "starting").iterdir():
        local = Path(seed.name)
        if (
            local.is_symlink() or not local.is_file()
            or local.stat().st_size != seed.stat().st_size
            or local.read_bytes() != seed.read_bytes()
        ):
            raise ValueError(f"changed or missing input {seed.name}")
    final = Path(".runner/final.txt")
    if final.parent.is_symlink() or final.is_symlink() or not final.is_file():
        raise ValueError("missing or linked final answer")
    return final.read_text(encoding="utf-8").removesuffix("\n")


def grade(answer: str, expected: str | dict[str, dict[str, object]]) -> None:
    if isinstance(expected, str):
        if answer != expected:
            raise ValueError("expected one exact configuration line")
        return
    actual = json.loads(answer, object_pairs_hook=unique_fields)
    if not isinstance(actual, dict) or actual.keys() != expected.keys():
        raise ValueError("answer must include exactly the required IDs")
    for item, reference in expected.items():
        record = actual[item]
        if not isinstance(record, dict) or record.keys() != reference.keys():
            raise ValueError(f"{item} has missing or extra fields")
        for key, value in reference.items():
            observed = record[key]
            if isinstance(value, list):
                # Receipt numbers in the dispatch log are decimal IDs. The request
                # leaves numeric versus string JSON representation unspecified.
                if key == "receipts" and isinstance(observed, list):
                    observed = [str(v) if type(v) is int else v for v in observed]
                if not isinstance(observed, list) or not all(isinstance(v, str) for v in observed):
                    raise ValueError(f"{item}.{key} must list primary record IDs")
                observed = sorted(observed)
                value = sorted(value)
            if observed != value:
                raise ValueError(f"incorrect {item}.{key}")


if __name__ == "__main__":
    # The trusted verifier passes the reference on stdin, separate from the answer.
    try:
        grade(read_answer(Path(sys.argv[1])), json.load(sys.stdin, object_pairs_hook=unique_fields))
    except (OSError, ValueError, RecursionError) as error:
        sys.exit(f"verify failed: {error}")
    print("answer and input checks passed")
