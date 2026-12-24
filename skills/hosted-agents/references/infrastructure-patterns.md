# Hosted worker implementation review

Use this guide when comparing implementations or testing the path from admission through teardown. The accompanying Python example models admission only. It replaces an earlier provider sketch that embedded credentials in commands. It performs no checkout, process launch, networking or credential handling.

## Source and image preparation

Resolve a repository identifier against an operator-managed catalog. Check that the authenticated principal may read that repository and revision. The control plane obtains a read-only snapshot via its own narrowly scoped credential broker. Materialize verified bytes in a fresh build environment. Keep the credential and any authenticated repository metadata outside the worker filesystem and snapshots.

Treat build scripts and dependencies as untrusted. Separate the source fetch from the build identity, restrict network destinations and run on an isolated host. Use structured argument vectors where execution is necessary. Preserve build failures. Record source revision, dependency lock digest, build definition, image digest and isolation domain. Before reusing an image, test it with a synthetic secret marker and an unrelated tenant. Inspect logs, image layers, remotes, caches and restored snapshots.

Prefer a generic dependency image if repository code changes frequently or sharing it would cross a permission boundary. Warm workers should contain only reusable base state. A restored private session needs a new authorization decision.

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

## Before enabling a provider

Run a cold launch, a correctly matched warm launch, a stale checkout, a cross-tenant restore request, a lost acknowledgment and a child still running at shutdown. Verify the actual worker and destination state using the provider's administrative interfaces. A local decision function cannot certify these properties.
