---
name: hosted-agents
description: "Design or diagnose remote sandboxes for background coding agents. Decide when a warm worker is ready, how clients resume a shared session and how to retire workers without leaking state."
---

# Admit a remote worker

Bind the request to an authenticated principal, tenant, repository, exact revision, image, permitted destinations and resource limits. Compare those values with observations from the control plane. An open terminal only proves that the transport works.

## Separate availability from readiness

For a request at revision B, evaluate the following observations in order. Stop at the first applicable row.

| Observation | Admission decision |
| --- | --- |
| Cancelled, expired, wrong tenant or image, or evidence of residual private state | Remove this worker from consideration. Verify ownership before destroying anything. |
| Identity, cleanliness or authorization unknown | Withhold access until verified. Quarantine a worker that fails isolation checks. |
| Lease differs from the requested lease | Wait for the controller to resolve ownership. Leave the checkout alone. |
| Worker holds A under the correct lease | Synchronize in isolation. Check the actual checkout and dependency versions again. |
| Worker holds B but startup checks are incomplete | Stream progress and withhold task execution. |
| All checks pass | Admit the session. Require a current lease and permission at each mutation. |

Bound waiting by the request deadline. The [offline admission example](scripts/sandbox_manager.py) simulates synchronization, waiting and admission. It assumes trusted observations. Test real isolation separately by placing an inert marker in one disposable tenant and checking a second tenant's files, caches, logs and restored snapshots.

## Decide what to keep warm

Trace queue wait, provisioning, checkout, dependencies and synchronization through the first successful task. If dependency installation dominates, prebuild a versioned base image. If revision synchronization dominates, a larger warm pool may cost more without saving time. Compare cold and warm runs on the same arrival trace, including stale workers, idle time and rebuilds.

Keep reusable layers free of private session state and credentials. Fetch authorized source through a separate broker. Restrict untrusted builds and worker network access. Use the [capacity and rollout checks](references/infrastructure-patterns.md) before enabling reuse.

## Reconnect and retire

The server assigns each accepted edit a sequence number. Bind a request ID to the actor, session, base revision and exact edit. On reconnect, replay events after the client's acknowledged cursor. If an edit lost its acknowledgment, look up the original request first. Return its prior result for an identical replay. Reject ID reuse with changed content. For a new edit against stale A, show the diff to B before accepting a revision.

Constrain descendants to the parent's remaining authority and shared budget. On stop, refuse new work, fence stale writers, cancel children and reconcile pending actions. Save only permitted artifacts, revoke credentials and verify teardown. Quarantine failed cleanup. A disconnected client may still have a running worker, so show cancellation requested and termination confirmed as separate states.
