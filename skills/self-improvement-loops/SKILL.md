---
name: self-improvement-loops
description: "Turn recurring agent failures into bounded edits to the agent's own harness, workflow or context policy. Compare candidate revisions with their parent and decide whether to retain an edit or continue evolutionary search."
---

# Test a proposed change to the agent

Pick one failed task and the closest success. Find the first decision at which the agent had enough information to act correctly. If the information never reached it, trace the omission back to the retrieval or scheduling step. Group failures by the violated check and the mechanism that could change the decision.

## Write a counterexample before proposing an edit

A batch worker reported success after exporting an empty file. The proposed fix rejects every empty export. Test it against a legitimately empty partition before spending another trial on the original failure.

| Expected IDs | Exported IDs | Required result |
| --- | --- | --- |
| A, B | none | Reject missing records |
| none | none | Accept a verified empty partition |
| A, B | A, A | Reject duplicated A and missing B |
| unavailable | none | Hold for the manifest |

The first fix breaks the second case. A count check misses the third. Compare record identities and multiplicities against an independently supplied manifest. If the evaluator accepts a known failure, repair it separately and measure the unchanged parent again.

## Decide which revision survives

Give the proposer permitted traces, the failure and preservation cases, the allowed edit area and prior rejected approaches. Keep a searchable archive linking each revision to its parent, delta, outcomes and restricted raw traces. Withhold validation inputs and scoring code. The controller enforces budgets and permissions, freezes the candidate and checks that protected files and instrumentation stayed intact.

Before running either revision, set the primary metric, cost limit, critical regressions and rule for inconclusive results. Pair tasks, models, tools and trial budgets. Count every assigned case, including timeouts. Repeat noisy comparisons. Report which tasks changed in each direction.

Replay the unchanged parent twice under the same load, then change batch composition if you control serving. If verdicts flip, repeat the comparison in interleaved order. A fixed seed and greedy decoding alone do not establish reproducibility. [Thinking Machines](https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/) traces one source of variation to batch-dependent numerical computation. Record unknown serving conditions as a limit.

One [two-split rule](references/loop-design-evidence.md) requires no regression on either the targeted cases or a separate validation set, with a gain on at least one. Reject a critical regression even if the aggregate improves. Keep the parent when the comparison is inconclusive. Every split used for selection informs the search. Test the frozen winner once on a fresh set of independent incidents.

## Bound further search

- For a context playbook, change one identified entry and replay cases that rely on adjacent entries. Revert a deletion that loses a working exception.
- For a population of harnesses, track quality and cost by lineage. Reduce sampling weight for parents with many offspring. Inspect similar proposals for a real change in behavior before paying to test them. Compare the search against a single simpler edit under the same total spend.
- Stop when the budget is exhausted or no proposal explains a different outcome. Preserve rejected changes and why they failed. Send the exact winning revision, residual risks, rollback target and monitoring check for authorized review.
