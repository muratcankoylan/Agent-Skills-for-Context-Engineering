---
name: self-managed-context
description: "Implement or train an agent to edit its own live context. Design the editable transcript, enforce rollback, steer the model's editing strategy and account for prefix cache loss."
---

# Let the model edit its working view

Reproduce the loss on one trace. If each tool call appends a new copy of the same board, try replacing the previous board by ID. A general editable file earns its cost when the model needs to combine operations such as updating a board, keeping an exact constraint and evicting a completed search.

## Make each edit a transaction

The runtime owns the event record. Give each worker a private mirror of authorized, settled turns with stable IDs, line-anchored headers and a base revision. Keep credentials and private reasoning out. Hold instructions, later user corrections, permissions, pending calls and effect receipts outside the editable region. If the runtime cannot separate these, leave history read-only.

1. Resolve proposed changes against the base revision. Reject unknown IDs, forged roles, malformed boundaries and split tool exchanges. Preserve original roles and provenance for unchanged events. Treat replacement prose as untrusted notes linked to the source events.
2. Rebuild the next request with current constraints from trusted records. Count the serialized messages, tool definitions, wrappers and receipt using the serving tokenizer or a calibrated estimate. Reserve space for output. Under `fit`, accept growth within the remaining limit. Under `shrink`, also reject growth relative to the unedited view after the same serialization round trip.
3. Publish atomically only if the revision and permissions still match. Return the outcome, revision, token delta and recovery action even on rejection or no match. Keep originals retrievable under the applicable retention policy.

A race during editing should produce a trace like this.

```text
r12  model proposes replacing completed searches S5 and S6
r13  user narrows scope to version 3 while job J9 is pending
     reject edit based on r12, refresh mirror, preserve J9
r14  replace S5 and S6 with "v3 rejected fixture F7, parser error E4"
     after checking both sources under the revised scope
```

A rollback restores the view. It cannot undo J9. Reconcile its destination receipt before any retry.

## Keep the next request viable

Report usage after each tool result. As space tightens, suggest finishing the current unit and consolidating settled work. Size urgent warnings from recent large results and enforce a separate hard page limit. On overflow, restore the last valid view, reapply current constraints and request a smaller page. Bound retries, elapsed time and spend even for edits. Stop with the unresolved state if no legal request fits.

## Price the edit by its position

With ordinary prefix caching, changing token 2,001 of a 20,000-token request leaves at most 2,000 tokens reusable. If the entire unchanged prefix is cached and the edit removes 500 tokens, the remaining 17,500 tokens still need prefill. Batch early edits when possible. Compare measured recomputation, wall time, recovered evidence and task success against the narrow replacement and existing policy.

## Change the editing strategy

When a model rarely edits, first separate failed edit requests from absent attempts. Replay a task with the current token count visible immediately after each tool result. Try a concrete instruction such as “replace the previous board after each move and keep the move number.” Compare overflow, invalid edits and task success against the same budget readout alone.

If steering is insufficient, select instruction variants on development tasks and freeze before held-out testing. For reinforcement learning, one option gives a cost advantage only on edit tokens among successful attempts. Test it against task reward alone under matched penalties and turn limits. Rewarding deletion alone encourages evidence loss.

The [research protocol](references/harness-protocol.md) details the training rule and suffix cache experiment. Its parser can convert generated text into a user turn. Preserve the runtime boundary above. Check the [model-specific results and limitations](references/evidence.md) before transferring findings from [Context Language Models](https://arxiv.org/abs/2609.37725).
