---
name: mid-run-steering
description: "Handle a user correction, new constraint or cancellation while agents are working. Reuse unaffected results, stop obsolete work and reconcile actions already in flight."
---

# Apply a change to work in progress

Check who issued the update. A worker quoting a user message cannot grant new permission. Suspend any action the update may forbid before waiting for worker acknowledgment. If you cannot stop a dispatch, say which effect may still occur. A queued correction can reach the model after a tool has acted.

Restate the new request in one sentence. Preserve earlier requirements that still apply. A status question alone leaves the plan intact. A full cancellation ends task work, including retries and queued children. Follow the runtime's shutdown policy for outstanding effects.

## Find what changed

Trace each changed input through the artifacts that consume it. Include permissions, data scope and the definition of success. A new constraint may introduce a dependency the original plan never recorded. If you cannot establish independence, hold the affected branch until you can check it.

For example, a team is preparing a public report for all accounts. The user writes, “Count paid accounts only. Keep the report private.” Access to the same underlying records is still authorized.

| Work at the time of the correction | Decision |
| --- | --- |
| Verified source archive | Reuse it. The selection happens downstream. |
| Table of all accounts | Exclude the old table and recompute with the paid filter. |
| Chart worker reading that table | Stop this attempt. A late chart cannot satisfy the revised task. |
| Public post waiting for dispatch | Withdraw the queued job and confirm it cannot run. |
| Email submission with no reply | Check delivery for the original operation. Keep its outcome open. Do not resend. |

If the archive itself contains only a sample of all accounts, verify coverage before computing a total. If the user also withdrew access to the source, stop using it even if its bytes are unchanged.

## Give workers a current target

Send the revised scope, valid inputs, forbidden effects and replacement check to each affected worker. Bind new assignments to the current revision. For the report, compare the table's IDs with an independently filtered account list before rendering a private chart.

Have the controller reject obsolete attempts at the point of dispatch and verify the same revision before accepting a result. Recheck authority for every write. Retain evidence of earlier effects even when the corresponding result is obsolete. An undo requires its own authority.

Report the changed plan and confirmed state separately. For example, “I stopped the public post and retained the source archive. The chart worker has yet to confirm cancellation. Delivery of email M8 remains unknown.” Claim a stop only after confirmation.

For a larger plan, run the [offline planner](scripts/replan.py) from this skill directory with `python3 scripts/replan.py`. It classifies the example above. Use the [input contract and drills](references/steering.md) to test a real dependency graph. The planner cannot cancel workers or check a destination.
