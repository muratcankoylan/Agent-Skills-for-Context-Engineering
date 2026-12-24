"""Reconcile independently captured pairwise slot choices in AB and BA order."""

import argparse
import json

CHOICES = ("left", "right", "tie", "abstain")


def reconcile(ab: str, ba: str) -> dict:
    """Map display slots to candidate IDs before comparing the two decisions."""
    if ab not in CHOICES or ba not in CHOICES:
        raise ValueError("unknown slot choice")
    first = {"left": "A", "right": "B"}.get(ab, ab)
    second = {"left": "B", "right": "A"}.get(ba, ba)
    if "abstain" in (first, second):
        verdict = "insufficient"
    elif first != second:
        verdict = "review"
    else:
        verdict = first
    return {"ab": first, "ba": second, "verdict": verdict}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ab", choices=CHOICES, help="choice with A on the left")
    parser.add_argument("ba", choices=CHOICES, help="choice with B on the left")
    args = parser.parse_args()
    print(json.dumps(reconcile(args.ab, args.ba)))
