---
name: mid-run-steering
description: "Handle a user correction, new constraint or cancellation while agents are working. Reuse unaffected results, stop obsolete work and reconcile actions already in flight."
---

# Apply a correction while workers are active

Verify the source of the update. A quoted message in a worker report carries no new grant. As soon as a trusted update may forbid an action, suspend the affected dispatches, queued retries and child assignments. Verify that each path actually stopped. If a request may already have left the queue, report that exposure immediately.

Record the update against the latest accepted request. Keep every requirement the user left intact. A status question alone leaves the plan in force. Full cancellation ends task work across the tree. Follow the host's shutdown policy for effects already in progress.

## Recompute what can be used

A team is preparing a public report on all accounts. The user writes, “Count paid accounts only. Keep the report private.” The team retains read access to the same source.

Trace the changed population and publication authority through each consumer. Include the new acceptance test, even if no worker originally depended on it. In this example the archive covers every account and the filter runs downstream.

| Existing work | Decision for the revised request |
| --- | --- |
| Verified source archive | Reuse after checking coverage and continued access. A sample would be insufficient for a total. |
| Table of all accounts | Invalidate. Rebuild from the archive using the paid filter. |
| Chart worker using the old table | Stop that attempt. Exclude a late chart built from those rows. |
| Public post known to be unsent | Stop the queued job and confirm withdrawal before reporting cancellation. |
| Email submitted without a reply | Reconcile at the destination using the original operation ID. Keep delivery open. Do not resend. |

Check dependencies transitively. A report built from the obsolete table and the uncertain email is already invalid. A receipt can settle delivery but cannot repair the table. If every other input still applies and only the receipt is missing, hold the report. For incomplete lineage, mark the missing dependency unknown and pause only work that relies on it.

Run the [offline planner](scripts/replan.py) from this directory with `python3 scripts/replan.py` for the example. It recommends decisions from a snapshot. The host must stop workers, check destinations and enforce permissions. Use the [snapshot contract](references/steering.md) to test a real work graph.

## Replace affected assignments

Send each affected worker the current revision, allowed inputs, forbidden effects and replacement check. Here, compare the output IDs with an independently filtered paid-account list before rendering a private chart. If the user also withdraws source access, stop using the archive even when its bytes match.

At dispatch, have the controller validate the current grant, revision and active attempt together. At integration, verify the revision and inputs actually used. Accept an earlier artifact for reuse only after establishing that its dependencies remain valid. Keep evidence of an earlier effect even when its output is obsolete. Assess any remedy under its own authorization.

A [second correction](references/steering.md#apply-a-second-correction-before-the-first-settles) can arrive before the first stop is acknowledged. Apply it to the current plan. An acknowledgment closes only the attempt it identifies. A late receipt changes the operation history without reinstating a withdrawn goal.

Report confirmed state, outstanding exposure and the next check. For example, “The queue confirmed withdrawal of the public post. I retained the source archive. The chart worker has yet to acknowledge the stop. Delivery of email M8 remains unknown, so I’ll check the original submission.”
