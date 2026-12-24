---
name: self-improvement-loops
description: "Turn recurring agent failures into bounded edits to the agent's own harness, workflow or context policy. Compare candidate revisions with their parent and decide whether to retain an edit or continue evolutionary search."
---

# Test an edit to the agent's own harness

Pair a failure with the closest success. Reconstruct what the agent saw at the first decision that could have prevented the failure. Identify the check that failed, whether the agent could influence it and which mechanism could change the outcome.

For example, two exports time out. One worker queried the wrong account until its budget expired. Another submitted the right request and lost the acknowledgment. A better account lookup may help the first. The second needs a destination check before a retry. Group failures by that distinction. If the evidence never reached the worker, trace the omission to the step that selected or scheduled it.

## Choose the smallest edit that can change the decision

| What the trace shows | First candidate to test |
| --- | --- |
| Correct evidence was visible but an instruction left the decision ambiguous. | Clarify one instruction. Include a near miss where the action must differ. |
| A single stored rule or example was stale. | Replace that entry and test adjacent exceptions. |
| Fresh entries repeatedly disappear during consolidation. | Compare context builders on the same histories. |
| Workers succeed individually but the integration drops their evidence. | Change the handoff or workflow. Replay late and missing results. |
| The intended action is clear but the harness loses state between calls. | Repair the state transition and interrupt it on both sides of the write. |
| A required invariant relies on model compliance. | Move enforcement into a trusted controller outside the editable area. Review that change independently. |

Keep the parent if a missing capability, measurement gap or incorrect grader prevents a fair test. If proposing a change to the optimizer itself, first compare a bounded sequence of edits against a fixed search policy. Match the total budget, including discarded attempts. Inspect the actual diffs for an optimizer that returns its input unchanged.

## Write the counterexample first

A worker declared success after exporting an empty file. Rejecting every empty export fixes that instance and breaks legitimate empty partitions. A count check also misses duplicates replacing missing rows.

| Independently expected IDs | Exported IDs | Required decision |
| --- | --- | --- |
| A, B | none | Reject missing records |
| none | none | Accept the verified empty partition |
| A, B | A, A | Reject duplicated A and missing B |
| unavailable | none | Hold for the manifest |

Compare identities and multiplicities with an independent manifest. If the verifier accepts a known defect, repair it separately and remeasure the unchanged parent.

## Decide which revision survives

Give the proposer the permitted edit area, verified failure patterns, passing behavior to preserve and previous attempts. Allow selective access to authorized development traces. Keep validation cases, scoring code and instrumentation outside its reach. Have the runtime enforce sandbox boundaries, permissions and budgets. Freeze the candidate, verify protected files and run interface checks before spending on full trials. Reject attempts that compromise measurement.

Pair parent and candidate by task, model, tools and trial budget. Record every assignment, including timeouts. Repeat noisy trials. Replay the unchanged parent first to estimate ordinary variation. If you control serving, vary batch composition and interleave revisions. [Thinking Machines](https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/) demonstrates batch-dependent numerical variation even with greedy decoding. Record unknown serving conditions as a limit.

Set the primary metric, critical regressions, cost limit and inconclusive rule in advance. The [two-split policy](references/loop-design-evidence.md#failure-driven-bounded-self-edits-self-harness) requires no loss on either targeted cases or a separate validation set, and a gain on at least one. Gaining three passes on targeted cases while losing one validation pass fails that rule. Also inspect individual regressions. A new duplicate write can disqualify a candidate despite gains on both splits.

Keep the parent on an inconclusive result. Every split used to choose a revision informs the search. Confirm the frozen winner on fresh, independent incidents before claiming transfer.

## Decide whether another generation is worth running

Keep each revision's source, delta, outcomes and restricted trace references together. Inspect an unchanged score for offsetting regressions, identical behavior or an insensitive grader. Use the [archive and comparison drill](references/search-protocol.md) to distinguish an improved input from a better builder and compare candidate quality against cost.

For parallel edits, test the combined revision again. For evolutionary search, keep viable alternatives and the seed available. Give heavily sampled parents less weight. Check similar proposals for a decision that separates them before paying for full evaluation. Compare against a single targeted repair at the same total spend.

Stop when the budget expires or no proposal predicts a different outcome. Preserve rejected revisions and reasons. Send the exact winner, evidence, remaining risks, monitoring check and rollback target for human review. Expanding permissions, changing the evaluator and promoting a revision each require independent authorization.
