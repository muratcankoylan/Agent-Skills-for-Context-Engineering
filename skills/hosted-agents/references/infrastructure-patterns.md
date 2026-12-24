# Hosted worker implementation review

Trace one request from source fetch through retirement. Use controller observations and destination receipts for the decisions below. The Python example models admission only. It performs no checkout, process launch, networking or credential handling.

## Source and image preparation

Resolve a repository identifier against an operator-managed catalog. Check that the authenticated principal may read that repository and revision. The control plane obtains a read-only snapshot via its own narrowly scoped credential broker. Materialize verified bytes in a fresh build environment. Keep the credential and any authenticated repository metadata outside the worker filesystem and snapshots.

Treat build scripts and dependencies as untrusted. Separate the source fetch from the build identity, restrict network destinations and run on an isolated host. Use structured argument vectors where execution is necessary. Preserve build failures. Record source revision, dependency lock digest, build definition, image digest and isolation domain. Before reusing an image, test it with a synthetic secret marker and an unrelated tenant. Inspect logs, image layers, remotes, caches and restored snapshots.

Prefer a generic dependency image if repository code changes frequently or sharing it would cross a permission boundary. Warm workers should contain only reusable base state. A restored private session needs a new authorization decision.

## Decide between a cold launch, a warm image and a private restore

First decide whether any unsaved work must survive. A new task needs a known revision and environment. A resumed session may need edits, open subtasks and receipts that exist only in its own history.

| Starting material | What can be reused | What must be established on launch |
| --- | --- | --- |
| Cold environment | Approved build recipe and dependency lock | Fetch the exact revision, run setup and check a representative command |
| Warm base | Verified reusable layers | Bind a new lease, establish the requested revision and recheck inputs to every reused build step |
| Private checkpoint | Permitted edits and artifacts belonging to this session | Verify tenant, session, base revision, checkpoint integrity and event cursor. Resolve outstanding effects before resuming. |

If revision B changes the dependency lock from A, checking out B on an A image leaves dependencies stale. Invalidate the affected layer, rebuild and verify it, or allocate a fresh environment. Compare actual time to first verified task against the cold path. For speculative warm-up, charge abandoned launches and expire unused leases. Avoid copying a private checkout based on tentative client input.

From `scripts/`, test the [admission decision](../scripts/sandbox_manager.py) without a provider. An old lease prevents synchronization even when the checkout is wrong.

```python
from dataclasses import replace
from sandbox_manager import Decision, Request, Worker, decide

request = Request("blue", "B", "base", "lease-2")
worker = Worker("blue", "A", "base", "lease-1", clean=True, ready=True)

def check(observed):
    return decide(request, observed, cancelled=False, expired=False)

assert check(worker) == Decision.WAIT
owned = replace(worker, lease="lease-2")
assert check(owned) == Decision.SYNC
building = replace(owned, revision="B", ready=False)
assert check(building) == Decision.WAIT
assert check(replace(building, ready=True)) == Decision.ADMIT
assert check(replace(building, tenant="green")) == Decision.RETIRE
```

The replacements above stand for new observations. In a deployment, read them back from the controller. A malformed identity or status raises `ValueError`. Withhold access and refresh the observation. The function assumes the caller has already checked principal, repository and budget. It cannot inspect a dependency lock, distinguish sessions or grant a lease.

## Capacity and lifecycle

For an initial capacity estimate, multiply measured arrival rate in sessions per second by mean service time in seconds. That gives mean concurrent demand under stable load. Replay actual bursts to size the queue and any warm reserve. Compare wait time saved against idle cost, image refreshes and stale synchronization. Reject child requests that exceed the parent allocation before reserving infrastructure.

| Event | Controller action | Evidence before proceeding |
| --- | --- | --- |
| New request | Authenticate, bind tenant and reserve an expiring lease | Request ID, budget reservation, immutable revision |
| Warm hit | Check image and absence of prior tenant state | Matching snapshot identity and clean environment |
| Revision drift | Synchronize in isolation or provision fresh | Actual checkout and dependency checks |
| Concurrent edit | Reject a stale base, show the current revision | One acknowledged event per request ID |
| Client reconnect | Resume from acknowledged cursor | No duplicated writes or lost events |
| Worker expires | Fence its lease at every effect destination | Late requests denied, disputed effects reconciled |
| Release | Cancel descendants, revoke access and destroy the environment | Cleanup acknowledgment and resource balance |

An operator needs to see the requested and effective revisions, active owner, remaining budget, next external effect and cancellation state. On reconnect, show uncertainty for a pending write until the destination confirms it. A queued cancel and a confirmed stop are different states.

## Reconnect two clients after a lost acknowledgment

1. Client A submits edit E at revision 6. The server commits revision 7 and records request E with its result, but the response is lost. Client B builds on 7 and commits 8.
2. A reconnects at cursor 6. Authenticate A, check current membership, then locate E by actor, session and request ID. If the original request matches, return its saved result at 7 along with the current head at 8. Do not apply E again or replace B's work. Reject a changed payload under E.
3. If the event stream no longer covers cursor 6, send a consistent authorized snapshot with its cursor, then replay events strictly after that cursor. Resume from the last contiguous event. A gap requires resynchronization. Token streaming alone cannot reconstruct the committed edits.
4. Repeat with A's membership revoked. The server must withhold the old receipt and snapshot. Keep the audit record of who requested each change separate from the service identity that executed it.

An edit wholly owned by the session store can commit state and the request result in one transaction. For a write to another service, persist the operation ID before dispatch, record the destination receipt afterward and reconcile any gap. A worker snapshot or a missing stream event cannot prove that the remote write failed.

## Account for child sessions

Bind a spawn request to its parent, actor, allowed scope, input revision, reservation and request ID. Reserve against a shared balance before allocating a worker. A duplicate request returns the existing child ID after authorization. A child cannot enlarge the parent's network access or reset the deadline. Let the parent poll status by ID without receiving child credentials.

Test a parent cancellation during child launch. Prevent new admissions, invalidate outstanding grants, enumerate reserved and running children and query the provider about uncertain allocations. Cancel or retire each confirmed child. Preserve disputed charges until reconciled. A missing local child process does not establish that the provider stopped billing.

## Recover the deliverable before teardown

Assume a worker finished a patch, the client disconnected and the credential expired. Check the session's retention policy and current authorization. If permitted, save a patch, exact base revision and verification results to the session's artifact store. Open it from a clean authorized client and verify that the patch applies to that base. A path into the old worker will disappear on termination.

If the request includes a remote commit, recheck the target, acting principal, author attribution and current revision at the destination. Obtain fresh scoped credentials only through the broker. An expired credential or a missing receipt leaves the remote result unresolved until the destination confirms it. Never turn permission to save a draft into permission to publish it.

Run a forced retirement during artifact transfer. The next client should see either the complete artifact or a recorded failure. When policy requires immediate disposal, report any lost edits and verify cleanup even if export failed. Track recovery failures separately from successful worker launches.

## Before enabling a provider

Run a cold launch, a correctly matched warm launch, a stale checkout, a cross-tenant restore request, a lost acknowledgment and a child still running at shutdown. Verify the actual worker and destination state using the provider's administrative interfaces. A local decision function cannot certify these properties.
