---
name: runtime-continuity
description: "Prepare a handover or resume interrupted work. Check the working revision, verify which worker owns pending writes and decide what can safely continue after a crash or timeout."
---

# Resume interrupted work

Start with the last effect you can verify. A checkpoint that says “sent” may have been persisted before dispatch. A checkpoint that still says “pending” may describe a write that already committed.

Compare the current request, permissions, workspace revision and local edits with the handoff. Keep unrelated edits. A test run on the base revision cannot certify the working tree. Recheck only the assumptions that depend on changed inputs.

Before handing work over, record the current revision, local changes, last check and its inputs, unresolved operations and the next permitted read. Name the event that transfers write access. If the next worker has to infer ownership from silence, the handover is incomplete.

An update may have arrived while the worker was offline. Compare the last applied instruction with the controller’s latest accepted request. Suspend affected dispatches while resolving any gap. A revoked request can still have an outstanding effect to investigate.

## Recover an operation

Look up the original operation at its destination. Match the account, target, operation ID, input revision and request content. A receipt for a previous revision answers a different question. If you control the caller, save this identity before dispatch and record the receipt separately after verification. Keep secrets out of the handoff.

Before issuing any write, verify current authority, remaining budget and exclusive ownership. A missed heartbeat cannot revoke the previous writer's access. If the destination can still accept writes from that worker, hold competing mutations until the controller can enforce the transfer.

| Destination evidence | Next action |
| --- | --- |
| Matching effect verified | Save the receipt and skip the write. |
| Matching attempt still queued or running | Follow that attempt within the polling budget. |
| Dispatch ruled out, or authoritative terminal failure with no effect and no outstanding attempt | Recheck preconditions and proceed if still authorized. |
| Lost reply or missing status | Treat delivery as unknown. Apply the replay test below. |
| Partial batch | Reconcile each independently committed item. A batch cursor cannot tell which acknowledgements were lost. |

For an unknown outcome, replay only if the [destination's idempotency contract](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) still covers the original key, identical request and all consequential effects through delivery. A service may deduplicate the record yet bill twice or notify twice. If coverage is unclear or the key expired, hold that operation and its dependents. Continue independent work. A compensating write needs its own authorization.

## Leave the next worker a decision

> Export E7, revision 41, staging account blue. The submit timed out. Receipt R40 covers revision 40 only. Status may lag and the original key has expired. Hold E7 and check the provider's delivery history for operation O41. The input validation report can still be prepared.

If the provider confirms O41 committed and the manifest matches revision 41, attach its receipt and close the export. If the lookup is empty, keep the hold. Record which check remains open, who can resolve it and when polling must stop.

Use the [restart drills](references/restart-drills.md) to test a dirty checkout, late worker and partial batch against an uninterrupted run.
