---
name: long-horizon-prompting
description: "Write or review a launch prompt for a long-running autonomous agent or parallel research team. Define success, worker handoffs, blocking review findings and when to stop or return partial work."
---

# Write the return condition first

Describe an artifact the recipient can check. Name the exact inputs, revision, units and invariants that determine success. Then construct the cheapest plausible wrong answer. If it satisfies the brief, revise the clause that admits it. For a prompt review, show that counterexample and the replacement wording.

For example, “speed up the importer without losing records” admits a run that duplicates a row and drops another while preserving the count. With a supplied benchmark and target, the revised brief could read as follows.

```text
Improve importer throughput to the supplied target on the frozen workload.
Edit the importer only. Keep the fixtures, benchmark and verifier unchanged.

Run the baseline and candidate under the supplied benchmark protocol in
the same environment. Compare every output record in order, including
duplicates, field values and error records. Exercise the comparison once
on a copy with one repeated row replacing a different row.

Return the patch, tested revision, commands, raw timings and record diff.
A mismatch fails the change. Missing baseline measurements leave the
speed claim unverified. Recheck the final revision after any correction.

Continue while an authorized step can close a remaining gap within budget.
Stop on verified success, cancellation, exhausted limits or a dependency
that blocks all permitted work. On an incomplete stop, report verified
results, outstanding operations, the exact gap and the next safe check.
Do not deploy.
```

If the target is missing, leave it as an explicit decision for the requester or frame the work as measurement. Avoid promising that an open question has a solution. The [annotated research prompt](references/cdc-prompt-annotated.md) illustrates exact definitions and exclusions. Its time instruction belongs to that experiment.

## Add delegation only where it changes the brief

For independent approaches, record each underlying idea, decisive test, evidence and blocking gap. Let workers form initial results independently. Reopen an abandoned idea only when new evidence or a changed method addresses the gap.

For ordered stages, give each worker its inputs, permitted edits, artifact format, verification command and failure response. Downstream work waits for the required checks. The [MASS examples](references/mass-handoff-contracts.md) show how to specify invalid values and missing handoffs.

A reviewer blocks success by demonstrating a violated requirement with a reproduction or counterexample. Send the owner the failing evidence, narrowed scope, acceptance test and remaining retry allowance. Track preferences separately. Require fresh evidence after the last edit.

## Deliver a runnable brief

Return the prompt separately from assumptions and controller requirements. Preserve explicit effort constraints within the operator's limits. Leave hard budgets, cancellation and permissions to the runtime. Writing the prompt grants no authority to launch it.

Use the [brief template](references/task-brief-template.md) for missing clauses. Consult [research findings](references/research-evidence.md) or [model-specific guidance](references/vendor-guidance.md) when deciding whether a proposed constraint merits a trial.
