---
name: runtime-continuity
description: "Prepare a handover or resume interrupted work. Check the working revision, verify which worker owns pending writes and decide what can safely continue after a crash or timeout."
---

# Hand work over without repeating an effect

Identify the first operation whose outcome the next worker would have to guess. Record the last verified result, its inputs and the next authorized read that could resolve the uncertainty. A checkpoint can precede a dispatch or trail a commit. Check both sides of that gap.

## Rebuild the starting state

Recover the current request from the controller. Compare it with the last instruction the previous worker applied. A correction can arrive while a worker is offline. Suspend affected dispatches until the revisions agree. After a cancellation, follow the host's rules for inspecting outstanding effects.

| Work to resume | Evidence to obtain | If it changed |
| --- | --- | --- |
| Local edits | Base revision, staged and unstaged differences, relevant untracked files and ownership | Preserve unrelated edits. Recheck the affected behavior on the current tree. A pass on the base covers only the base. |
| Paginated scan | Snapshot, filter, sort order and cursor, including the tie-breaker for equal keys | Recover the same snapshot or restart the affected scan. A new row before a page boundary can invalidate every later offset. |
| Write | Original request, operation identity, current grant and evidence of ownership transfer | Hold competing writes until the controller or destination can reject the old writer. A missed heartbeat cannot revoke access. |

When a checkpoint is missing, reconstruct progress from verified artifacts and destination records. Mark the interval you cannot reconstruct. An unrelated check can continue within its own permissions and budget.

## Recover an operation

If you control the caller, persist the intent before dispatch. Include account, target, operation ID, request revision, immutable content reference and any retry key. Record the observed result separately. Keep credentials out of the handoff.

Look up the original operation at its destination using permitted reads. Check all identifying fields. A matching key with different content is a conflict. A matching acceptance receipt can still leave delivery pending.

| Evidence for the exact operation | Action |
| --- | --- |
| All required effects verified | Save the receipt and close the item. |
| Queued or running | Follow that attempt within a bounded polling window. |
| Dispatch ruled out, or terminal failure with no effect and no outstanding attempt | Recheck preconditions, ownership, grant and budget before a fresh attempt. |
| Missing status, stale list view or lost reply | Record an unknown outcome. Apply the replay test below. |
| Partial batch | Reconcile each independently committed item. Preserve pending and completed IDs when resuming the remainder. |

For an unknown outcome, check the [destination's idempotency contract](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/). Does it cover the identical request under the original key, in this account, through the latest possible arrival of the retry? Does the guarantee extend to billing, notifications and downstream delivery? If every answer is yes, recheck authority, ownership, budget and preconditions before replay. Otherwise hold that operation and its dependents. A compensating write needs its own authorization.

## Leave a decision the next worker can verify

> Staging account blue, export E7, revision 41. Controller transfer 19 gives the successor exclusive write access. The submit timed out. Receipt R40 covers revision 40. Status may lag and the retry key expired. Hold E7. Check delivery history for operation O41 until the polling budget ends, then escalate to the export owner. Input validation can continue independently.

Close E7 only if the destination confirms O41 and its delivered manifest matches revision 41. An empty lookup leaves the hold in place. Include the relevant evidence locations, outstanding checks and transfer event in the handoff so the successor can verify them.

Use the [dirty checkout and partial export records](references/restart-drills.md) to prepare the handoff. To test a controller, [interrupt a simulated write](references/restart-drills.md#simulated-write-handoff) and compare its full event history with an uninterrupted run.
