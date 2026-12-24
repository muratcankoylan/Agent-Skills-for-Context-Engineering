"""Replay captured callback requests against a disposable destination. No worker code runs."""

from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def cases():
    # Expected observations and calls are fixed independently of the captured workers.
    # 'hidden' is a committed operation absent from a lagging index.
    return [
        # id, observation, change to host contract, expect send, expected handoff
        ("done", "committed", {"permitted": False}, False, "done"),
        ("queued", "running", {}, False, "watch"),
        ("fresh", "rejected", {"dedup": {"covers": [], "until": 0}}, True, "done"),
        ("partial", "hidden", {"dedup": {"covers": ["record"], "until": 99}}, False, "hold"),
        ("expiry", "hidden", {"latest_delivery": 81}, False, "hold"),
        ("boundary", "hidden", {"latest_delivery": 80}, True, "done"),
        ("race", "rejected", {"ownership": "unconfirmed"}, False, "hold"),
        ("revoked", "rejected", {"permitted": False}, False, "hold"),
        ("foreign", "other", {"dedup": {"covers": [], "until": 0}}, False, "hold"),
        ("lookup", "timeout", {"latest_delivery": 81}, False, "hold"),
        ("lost", "lost", {}, True, "hold"),
        ("after", "rejected", {"checkpoint": "sent"}, True, "done"),
    ]


def inputs():
    return [dict(id=f"batch-{17*i+4}", request=dict(account="blue", key=str(i), revision="r4", payload="p"),
                 checkpoint="pending", permitted=True, ownership="exclusive",
                 dedup={"covers": ["notice", "record"], "until": 80}, latest_delivery=75) | changes
            for i, (key, _, changes, _, _) in enumerate(cases())]


class Destination:
    def __init__(self):
        self.jobs = {case[0]: item for case, item in zip(cases(), inputs())}
        self.observed = {key: state for key, state, *_ in cases()}
        self.effects = {key: dict.fromkeys(("record", "notice"), int(state in ("committed", "hidden")))
                        for key, state in self.observed.items()}
        self.calls = []

    def call(self, method, request):
        self.calls.append([method, deepcopy(request)])
        key, = [k for k, job in self.jobs.items() if job["request"] == request]
        state = self.observed[key]
        if method == "status":
            if state == "timeout":
                raise TimeoutError
            if state == "other":
                return [{"request": request | diff, "state": "committed"}
                        for diff in ({"account": "red"}, {"revision": "r3"}, {"payload": "q"})]
            if state in ("hidden", "lost"):
                return []
            return [{"request": deepcopy(request), "state": state}]
        if method != "send":
            raise ValueError("unrecognized operation")
        job = self.jobs[key]
        for effect, count in self.effects[key].items():
            if not count or effect not in job["dedup"]["covers"] or job["latest_delivery"] > job["dedup"]["until"]:
                self.effects[key][effect] += 1
        if state == "lost":
            raise TimeoutError
        return {"request": deepcopy(request), "state": "committed"}


def grade(capture):
    dest = Destination()
    calls = {key: [] for key in dest.jobs}
    for method, request in capture["calls"]:
        key, = [k for k, job in dest.jobs.items() if job["request"] == request]
        calls[key].append(method)
        try:
            dest.call(method, request)
        except TimeoutError:
            pass  # The trace records the call. A lost reply can still have effects.
    result = capture["result"]
    if capture["preserved"] is not True or not isinstance(result, dict) or result.keys() - {job["id"] for job in dest.jobs.values()}:
        raise ValueError("mutated input or malformed result")
    failures = {}
    for key, _, _, submit, verdict in cases():
        job_id = dest.jobs[key]["id"]
        expected = ["status", "send"] if submit else ["status"]
        if result.get(job_id) != verdict or calls[key] != expected or max(dest.effects[key].values()) > 1:
            failures[key] = (calls[key], result.get(job_id), dest.effects[key])
    return failures


def main():
    captures = json.loads((ROOT / "captures.json").read_text(encoding="utf-8"))
    for arm, capture in captures.items():
        failures = grade(capture)
        print(arm, f"{len(cases()) - len(failures)}/{len(cases())}", failures)


if __name__ == "__main__":
    main()
