"""Regrade the recorded decisions without importing a submitted policy."""

import json
from pathlib import Path

if __package__:
    from .cases import cases
else:
    from cases import cases


def grade(outcomes, *, original=False):
    expected = {name: wanted for name, _, wanted in cases()}
    if not isinstance(outcomes, dict) or outcomes.keys() != expected.keys():
        raise ValueError("expected exactly one result per case")
    if not original:
        # The submitted effect remains open. A known obsolete dependent read is invalid.
        for name in ("withdrawal", "combined", "new_scope"):
            expected[name]["follow"] = "discard"
    return {name: result == {"decisions": expected[name], "preserved": True}
            and result["preserved"] is True for name, result in outcomes.items()}


if __name__ == "__main__":
    for arm, capture in json.loads(Path(__file__).with_name("captures.json").read_text()).items():
        for key in ("original", "corrected"):
            scores = grade(capture["outcomes"], original=key == "original")
            print(arm, key, sum(scores.values()), "/", len(scores),
                  "mismatches", [k for k, passed in scores.items() if not passed])
