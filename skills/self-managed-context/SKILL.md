---
name: self-managed-context
description: "Implement or train an agent to edit its own live context. Design the editable transcript, enforce rollback, steer the model's editing strategy and account for prefix cache loss."
---

# Give the model control over its working context

Reproduce the failure on a trace. A sequence of obsolete board states may need only an operation that replaces the previous board by ID. A model that must preserve one constraint verbatim, update a board and evict a completed search may benefit from a general editor.

Fork the same checkpoint three ways. Continue with the current summary policy, a fixed set of model-selected operations and a general editor. Keep the next task and total spend limit fixed. Change a constraint just before the edit and check the next action against it. Prefer the narrowest interface that preserves the result, honors the correction and fits the budget.

## Keep the runtime in charge of the record

Give each worker a private file containing only authorized, settled turns. Render stable IDs and line-anchored headers against a base revision. Keep credentials and private reasoning out. Hold trusted instructions, later user corrections, permissions, pending operations and effect receipts in runtime-owned records outside the editable region. If the runtime cannot separate these, keep history read-only.

Treat file edits as proposals. The [research parser](references/harness-protocol.md#parse-back-rules) can turn generated prose into a user message. Use stricter rules for deployed agents.

1. Resolve the edit against its base. Reject unknown IDs, forged roles, malformed boundaries and split tool exchanges. Preserve original roles and provenance on surviving events. Bind replacement text to its sources as untrusted notes.
2. Rebuild the next request with current trusted constraints. Count serialized messages, tools, wrappers and receipt with the serving tokenizer or a calibrated estimate. Reserve output space. Under `fit`, permit growth within the limit. Under `shrink`, also reject growth relative to the original after the same serialization round trip.
3. Commit atomically only if revision and permissions still match. Return the outcome, revision, token delta and recovery action, even for rejection or no match. Retain recoverable originals according to policy. If acknowledgement is lost, check the committed revision before retrying.

## Exercise a correction during an edit

```text
r12  Worker proposes replacing completed searches S5 and S6.
r13  User narrows scope to v3 while job J9 is pending.
     Reject the r12 proposal. Refresh the mirror. Keep J9 pending.
r14  After checking both sources, retain a note linked to S5 and S6.
     "v3 rejected fixture F7 with parser error E4. Check the v3 grammar."
```

Verify that the next rendered request carries the correction, unresolved job and evidence links. Rolling back the view cannot undo J9. Reconcile its destination receipt before any retry. [Test the file, event record and next request separately](references/harness-protocol.md#test-a-deployment-before-enabling-writes).

## Recover from pressure without repeating work

Show usage after every tool result. At low fill, report size. As space tightens, ask the model to consolidate settled work, retaining exact verified values, rejected candidates and reasons, commands tried and the next action. Size urgent warnings from recent large results. Independently cap each result.

On overflow, restore the last valid view with current permissions and constraints. Identify the oversized output and request a smaller page. Bound retries, elapsed time and spend for edits too. If an unchanged retry would repeat the overflow, fall back to scheduled compaction or stop with unresolved state.

## Measure the cost of editing

With ordinary prefix caching, changing token 2,001 of a 20,000-token request leaves at most 2,000 reusable. After a net removal of 500 tokens, even a full prefix hit leaves 17,500 to prefill. Check for template changes on an unedited replay before attributing misses to the model. Try batching early edits. Compare recomputation, elapsed time, evidence recovery and task success across the three policies.

If edits are rare, distinguish rejected proposals from absent attempts. Compare the readout alone with a concrete instruction such as “Replace the previous board after each move and keep the move number.” Measure invalid edits, overflow and outcomes. Select variants on development tasks and freeze before held-out evaluation.

For training, the [efficiency advantage](references/harness-protocol.md#rl-advantage) applies only to edit tokens in successful runs with at least two successes in the group. Compare against task reward alone under matched penalties and turn limits. Review the [model and evaluation limits](references/evidence.md) before transferring results from [Context Language Models](https://arxiv.org/abs/2609.37725).
