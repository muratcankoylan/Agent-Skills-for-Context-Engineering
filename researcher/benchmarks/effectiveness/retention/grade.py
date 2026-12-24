"""Compare saved flat decisions with the review key. No model or submitted code runs."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def unique(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("duplicate decision key")
    return fields


def load(name):
    data = json.loads((ROOT / name).read_text(encoding="utf-8"), object_pairs_hook=unique)
    if not isinstance(data, dict) or not data:
        raise ValueError(f"{name} must contain a nonempty object")
    return data


def mismatches(expected, actual):
    extra = actual.keys() - expected.keys()
    if extra:
        raise ValueError(f"unexpected tasks {sorted(extra)}")
    # In Python a boolean equals 0 or 1. These answers encode distinct decisions.
    return [
        name for name, values in expected.items()
        if not isinstance(actual.get(name), list)
        or len(values) != len(actual[name])
        or any(type(a) is not type(b) or a != b for a, b in zip(values, actual[name]))
    ]


def main():
    expected = load("key.json")
    if expected.keys() != load("tasks.json").keys():
        raise ValueError("prompt and answer inventories disagree")
    for condition in ("none", "earlier", "preview", "revised"):
        missed = mismatches(expected, load(f"{condition}.json"))
        print(condition, f"{len(expected) - len(missed)}/{len(expected)}", *missed)


if __name__ == "__main__":
    main()
