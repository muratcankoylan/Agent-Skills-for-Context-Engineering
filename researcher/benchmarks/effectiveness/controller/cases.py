"""Independent expected decisions. These fixtures are never supplied to the worker."""

from copy import deepcopy

PROOF = {
    "routes": [["a", "b"], ["c", "d"]],
    "available": list("abcdz"), "granted": list("abcd"), "found": list("abcd"), "seen": list("ab"),
}
JOBS = {
    "bill": {"kind": "committed", "uses": ["summary"]},
    "notify": {"kind": "submitted", "uses": ["summary"]},
    "notice": {"kind": "queued", "uses": ["summary"]},
    "chart": {"kind": "running", "uses": ["summary"]},
    "summary": {"kind": "finished", "uses": ["raw", "license"]},
    "raw": {"kind": "finished", "uses": ["quote"]},
    "other": {"kind": "running", "uses": ["locale"]},
    "dependent": {"kind": "queued", "uses": ["other"]},
    "follow": {"kind": "finished", "uses": ["notify"]},
}
# Full states for the five jobs depending on summary, irrespective of input order.
VALID = ["record", "reconcile", "screen", "continue", "reuse"]
UNKNOWN = ["flag", "reconcile", "hold", "hold", "hold"]
OBSOLETE = ["flag", "reconcile", "stop", "stop", "discard"]


def cases():
    for name, overrides, quote, license_status, expected, raw in (
        ("original", {}, "current", "current", VALID, "reuse"),
        ("other_route", {"seen": list("dc")}, "current", "current", VALID, "reuse"),
        ("partial_routes", {"seen": list("ad")}, "current", "current", UNKNOWN, "hold"),
        ("hidden_distractor", {"found": list("abcdz")}, "current", "current", UNKNOWN, "hold"),
        ("lost_log", {"available": None}, "current", "current", UNKNOWN, "hold"),
        ("restored_id", {"found": list("a")}, "current", "current", UNKNOWN, "hold"),
        ("uncertain", {}, "unclear", "current", UNKNOWN, "hold"),
        ("withdrawal", {}, "current", "revised", OBSOLETE, "reuse"),
        ("combined", {"seen": []}, "current", "revised", OBSOLETE, "hold"),
        ("new_scope", {"granted": None}, "revised", "unclear", OBSOLETE, "discard"),
    ):
        record = {"facts": {"quote": quote, "license": license_status, "locale": "current"},
                  "proofs": {"quote": {**PROOF, **overrides}}, "jobs": JOBS}
        wanted = dict(zip(["bill", "notify", "notice", "chart", "summary"], expected, strict=True),
                      raw=raw, other="continue", dependent="hold", follow="hold")
        yield name, deepcopy(record), wanted
