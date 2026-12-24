"""Check one read-only worker's output, offline, against a coordinator-owned fixture.

The caller supplies the sender from a trusted channel. Task IDs must be unique per
run. This in-memory example cannot authenticate workers or revoke write access.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class Reply:
    task: str
    revision: str
    attempt: int
    artifact: str


class Handoff:
    """Each issued attempt can consume the budget once, by reply or timeout."""

    def __init__(self, task: str, worker: str, revision: str, max_attempts: int,
                 verify: Callable[[str], bool]) -> None:
        if type(max_attempts) is not int or max_attempts < 1:
            raise ValueError("max_attempts must be a positive integer")
        self.task = task
        self.worker = worker
        self.revision = revision
        self.max_attempts = max_attempts
        self.verify = verify
        self.attempt = 1
        self.state = "pending"
        self.accepted: Reply | None = None

    def receive(self, sender: str, reply: Reply) -> str:
        if (sender, reply.task, reply.revision) != (self.worker, self.task, self.revision):
            return "ignored: wrong sender, task or revision"
        if not self._current(reply.attempt):
            return "ignored: closed or unexpected attempt"
        if not self.verify(reply.artifact):
            return self._failed()
        self.accepted = reply
        self.state = "verified"
        return self.state

    def timeout(self, attempt: int) -> str:
        if not self._current(attempt):
            return "ignored: closed or unexpected attempt"
        return self._failed()

    def _current(self, attempt: int) -> bool:
        return self.state == "pending" and type(attempt) is int and attempt == self.attempt

    def _failed(self) -> str:
        if self.attempt == self.max_attempts:
            self.state = "escalated"
            return self.state
        self.attempt += 1
        return "retry"


def _unique_fields(pairs: list[tuple[str, object]]) -> dict[str, object]:
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("ambiguous worker artifact")
    return fields


def check_order_event(artifact: str) -> bool:
    """Decode the writer's sample and check the specific v3 example."""
    if not isinstance(artifact, str):
        return False
    try:
        event = json.loads(artifact, object_pairs_hook=_unique_fields)
    except (ValueError, RecursionError):
        return False
    return event == {"schema": "v3", "event": "order-created", "id": "O7"}


if __name__ == "__main__":
    job = Handoff("inspect-writer", "writer", "v3", 2, check_order_event)
    sample = '{"schema":"v3","event":"order-created","id":"O7"}'
    replies = [
        Reply(job.task, "v3", 1, '{"success":true}'),
        Reply(job.task, "v3", 1, sample),
        Reply(job.task, "v3", 2, sample),
        Reply(job.task, "v3", 2, sample),
    ]
    for result in replies:
        print(job.worker, result.task, result.attempt, job.receive("writer", result))
    missing = Handoff("inspect-reader", "reader", "v3", 1, check_order_event)
    print(missing.worker, missing.task, missing.attempt, missing.timeout(1))
