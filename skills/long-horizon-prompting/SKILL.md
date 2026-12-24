---
name: long-horizon-prompting
description: "Write or review a launch prompt for a long-running autonomous agent or parallel research team. Define success, worker handoffs, blocking review findings and when to stop or return partial work."
---

# Write a brief that can survive a change of worker

Write the condition for accepting the final artifact. Name the consumer, inputs, revision, units and invariants. Then construct the cheapest plausible wrong answer. If it passes, change the clause or the check that admitted it. Test a valid boundary case too. A stricter requirement can silently exclude a valid solution.

For example, “speed up the importer without losing records” admits a run that duplicates a row and drops another while preserving the count. With a supplied benchmark and target, the brief could read

```text
Improve importer throughput to the supplied target on the frozen workload.
Edit the importer only. Leave fixtures, benchmark and verifier unchanged.

Run the baseline and candidate under the supplied benchmark protocol in
the same environment. Compare every output record in order, including
duplicates, field values and error records. Test the comparison on a
copy with one repeated row replacing a different row. Confirm that
legitimate duplicate inputs still produce their expected records.

Return the patch, tested revision, commands, raw timings and record diff.
A mismatch fails the change. Missing measurements leave the speed claim
unverified. Recheck the final revision after any correction.

Continue while an authorized step can close a remaining gap within budget.
Stop on verified success, cancellation, exhausted limits or a dependency
that blocks all permitted work. On an incomplete stop, report verified
results, outstanding operations, the exact gap and the next safe check.
Do not deploy.
```

If the target is absent, frame the work as measurement or identify the decision the requester needs to make. For open research, define a useful incomplete result without assuming the problem has a solution. The [annotated research prompt](references/cdc-prompt-annotated.md) shows how to define edge cases and how conflicting return instructions can undermine a brief.

## Specify what survives interruption

At an expensive or irreversible step, save the artifact revision, input IDs, last verified result and evidence, pending operations, remaining limits and next unresolved check. On resume, consult the controller for current limits. Reconcile operations and compare revisions before carrying a result forward. The old importer's timings belong to the old build even if the patch looks trivial.

Pair each instruction to persist with a test that could stop a bad approach. For the importer, require a workload ID check before tuning. For a research search, record the unresolved assumption and what evidence would justify another attempt. Preserve checked partial work on cancellation.

## Write the clauses that connect workers

For independent search, give each worker a distinct question or hypothesis. Record its idea, decisive test, evidence and first unresolved assumption before sharing conclusions. Two workers using different libraries to batch the same writes may be pursuing one idea. Reopen a stalled route only when a new observation or method addresses the gap. If independence matters, state which sources, previous attempts and reference answers workers may see.

For dependent stages, name the exact input, permitted edits, result format, verification command and failure response. In the [importer handoff](references/task-brief-template.md#worked-handoff-for-the-importer), a failed comparison blocks timing. The [MASS case study](references/mass-handoff-contracts.md) applies the same principle to a multi-stage analysis.

Require a reviewer to show the violated requirement, reproduction and failing evidence. Give the owner the narrowed scope, acceptance check and remaining attempts. Track preferences separately. Retest affected checks after the last edit. A missing mandatory result leaves the claim open.

## Return the brief

Deliver the launch text separately from assumptions and controller requirements. For a review, include the counterexample and replacement wording. Preserve explicit effort limits. The runtime must enforce permissions, budget and cancellation. Writing the prompt grants no authority to run it.

Use the [review rubric](references/task-brief-template.md#pre-launch-evaluation-rubric) to rehearse a failure before launch. Consult [research evidence](references/research-evidence.md) or [model-specific guidance](references/vendor-guidance.md) to choose which instruction to test on matched tasks.
