---
name: hosted-agents
description: "Design or diagnose remote sandboxes for background coding agents. Decide when a warm worker is ready, how clients resume a shared session and how to retire workers without leaking state."
---

# Decide when a remote worker can take a task

Read the request and the control plane's observations side by side. Bind the authenticated principal, tenant, repository, revision, image, allowed destinations and resource limits to the session. A terminal prompt proves that the transport works. It tells you nothing about which checkout the worker will use.

## Admit a worker under its current lease

Suppose the client requests revision B. Stop at the first applicable row. Keep access closed until admission succeeds.

| Observation | Controller action |
| --- | --- |
| Cancelled, expired, wrong tenant or image, or residual private state | Remove the candidate from consideration. Quarantine failed isolation. Check ownership separately before teardown. |
| Identity, cleanliness or authorization unknown | Obtain a trusted observation or deny admission. |
| Lease differs from the requested lease | Wait for the controller to resolve ownership. Leave the checkout alone. |
| Worker holds A under the correct lease | Synchronize in isolation. Inspect the resulting checkout and dependency versions. |
| Worker holds B but startup checks are incomplete | Stream progress until the checks finish or the request deadline expires. |
| All checks pass | Admit the session. Recheck lease and permission at each mutation. |

Run `python3 scripts/sandbox_manager.py` from this skill to see [three admission decisions](scripts/sandbox_manager.py). In the [lease drill](references/infrastructure-patterns.md#decide-between-a-cold-launch-a-warm-image-and-a-private-restore), an old lease and stale checkout occur together. Synchronizing first would overwrite another worker's workspace.

Keep ownership, current revision and cancellation state in the controller. A private checkpoint may restore a process that still believes it holds a lease. Require each destination to reject obsolete owners. If a destination lacks that check, confirm the previous worker has stopped and reconcile its effects before reassignment.

## Find the expensive part of startup

Measure queue wait, provisioning, checkout, dependency preparation and synchronization through the first successful task. Prebuild a versioned image when dependency installation dominates. When most time goes to updating stale checkouts, measure how often warm workers need a rebuild. Compare cold and warm launches on the same arrival trace, charging idle capacity and abandoned starts.

A shared image may contain reusable dependencies. A private restore can include unsaved edits and needs fresh authorization. Fetch approved source through a separate credential broker, isolate untrusted builds and restrict network access. Before sharing anything, plant an inert marker in a disposable tenant. Search another tenant's files, logs, caches and restored snapshots for that marker. See the [image and capacity checks](references/infrastructure-patterns.md).

## Resume without replaying edits

Have the server assign sequence numbers. Bind each edit ID to actor, session, base revision and exact payload. If the client loses an acknowledgment, check current access and look up that ID **before** rejecting a stale base. An identical replay gets its saved result and the current head. A changed payload under the same ID fails. For a new edit against A, show the diff to B and obtain a revision against the current base.

Resume events after the client's last contiguous acknowledgment. Use the [two-client drill](references/infrastructure-patterns.md#reconnect-two-clients-after-a-lost-acknowledgment) for expired cursors, intervening edits or revoked membership.

## Retire the session

Constrain each child to the parent's remaining authority and shared budget. On stop, refuse new work, block obsolete writers, cancel descendants and reconcile pending actions. Verify [artifact recovery](references/infrastructure-patterns.md#recover-the-deliverable-before-teardown), revoke credentials and verify teardown. Quarantine failed cleanup. Report the last verified revision, deliverable location, unresolved effects and remaining allocations. Show cancellation requested and termination confirmed separately. A disconnected client may still have a running worker.
