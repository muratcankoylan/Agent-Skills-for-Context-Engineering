"""Offline admission model for hosted workers. No infrastructure or credentials.

A controller would obtain these observations from trusted services immediately
before admission and enforce the lease at every write. This pure function shows
the decision only. It does not acquire a lease or provision an environment.
"""

from dataclasses import dataclass, replace
from enum import Enum


class Decision(str, Enum):
    RETIRE = "retire"
    WAIT = "wait"
    SYNC = "sync"
    ADMIT = "admit"


@dataclass(frozen=True)
class Request:
    tenant: str
    revision: str
    image: str
    lease: str


@dataclass(frozen=True)
class Worker:
    tenant: str
    revision: str
    image: str
    lease: str
    clean: bool
    ready: bool


def decide(request: Request, worker: Worker, *, cancelled: bool, expired: bool) -> Decision:
    """Reject malformed observations before comparing trusted identities.

    RETIRE removes a candidate from consideration. Teardown requires separate
    authority and a fresh lease check, especially after reassignment.
    """
    for record in (request, worker):
        identities = (record.tenant, record.revision, record.image, record.lease)
        if not all(isinstance(value, str) and value.strip() for value in identities):
            raise ValueError("admission requires nonblank identity strings")
    if not all(isinstance(flag, bool) for flag in (cancelled, expired, worker.clean, worker.ready)):
        raise ValueError("admission requires boolean status flags")
    if cancelled or expired or not worker.clean:
        return Decision.RETIRE
    if worker.tenant != request.tenant or worker.image != request.image:
        return Decision.RETIRE
    if worker.lease != request.lease:
        return Decision.WAIT
    if worker.revision != request.revision:
        return Decision.SYNC
    return Decision.ADMIT if worker.ready else Decision.WAIT


if __name__ == "__main__":
    request = Request("blue", "B", "image-7", "lease-3")
    ready = Worker("blue", "B", "image-7", "lease-3", True, True)
    for observation in (replace(ready, revision="A"), replace(ready, ready=False), ready):
        print(observation, decide(request, observation, cancelled=False, expired=False).value)
