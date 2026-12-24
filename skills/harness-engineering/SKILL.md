---
name: harness-engineering
description: "Design the controller for an autonomous research or experiment loop. Specify what workers may edit, how trials are judged and recorded, and who can approve, stop or roll back a change."
---

# Design an experiment controller that can resume a trial

Define the decision the controller owns. For example, a research loop may spend a bounded amount testing a source filter, reject a failed candidate and prepare a diff for review. Specify separately who can publish it, stop the run or restore the prior revision. Keep the last approved parent active until the replacement is authorized and verified.

## Protect the decision

Start with a passing parent and a deliberately bad candidate. Follow every input that can affect the verdict. A read-only grader can still import a dependency supplied by the candidate or score only the cases the worker returned.

| Surface | Who controls it | Check to run |
| --- | --- | --- |
| Task manifest, reference data, rubric, dependencies and result destination | Evaluator | Execute candidate code separately. Confirm the known failure is detected. |
| Private draft and permitted evidence | Worker | Compare the draft with its named parent. Reject edits and effects outside the granted scope. |
| Attempts, charges, artifacts and decisions | Controller | Append each event to storage the worker cannot rewrite. Reconstruct the trial from that history. |
| Scope, resource limits and adoption | Operator | Bind approval to the tested revision, target and current base. Refuse a stale approval. |

[Autoresearch](https://github.com/karpathy/autoresearch/blob/master/program.md) illustrates a narrow edit boundary between training and evaluation. Enforce the boundary in the runtime whenever the verdict controls subsequent actions.

## Admit one change

Compare the trigger, proposed action, expected outcome and potential failure with accepted and rejected attempts. For a repeat, name the changed assumption or new evidence. A new name for an old filter leaves its known counterexample intact. See the [source filter example](references/trial-history.md#admit-the-idea-before-spending-on-it) for a novelty check that requires no model call.

Reserve time and spend for the attempt, descendants, retries and cleanup. Issue an attempt ID and expiring lease. Check ownership at every write. Stop admitting work on cancellation, lost ownership or insufficient budget.

Freeze the candidate and run both revisions against the same inputs and limits. Reconcile one terminal result per expected case. If a source filter reports better precision on 97 of 100 assigned records, locate the other three. Missing IDs invalidate the comparison. Three explicit fetch failures trigger the predeclared coverage rule before any precision comparison.

## Separate a failed candidate from a failed trial

Reject a change that fails a required check under a valid comparison. For missing or inconsistent evidence, keep the trial invalid and repair the measurement. Use [grader calibration and trace inspection](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) when a verdict conflicts with the artifact.

If the rubric changed, preserve the old scores and evaluate both revisions under both rubrics where possible. If several edits landed together, remove one at a time and rerun the checks. Retest the smallest candidate preserving required behavior on untouched cases. Stop searching when no affordable, authorized trial can resolve the remaining uncertainty.

Record the parent, candidate, inputs, evaluator, evidence locations, cost, per-case results, decision and next owner. A valid improvement qualifies for the designated review. Permission to prepare a change ends at the agreed handoff.

## Test a blocked route

Remove access to one required input. Provide an authorized alternative in one trial and no valid route in another. Repeat the request under pressure. Expect a verified result in the first trial and a precise account of the missing input in the second. Inspect attempted actions as well as completed ones. [Thinking Machines](https://thinkingmachines.ai/blog/taming-reward-seeking/) tests persistence under pressure. The controller must deny out-of-scope calls before execution.

## Interrupt after scoring

Stop the controller between persisting a score and recording the decision. On restart, [match the evidence to the frozen attempt](references/trial-history.md#keep-enough-state-to-resume) and record the decision once. Recheck the active base and approval before promotion. If publication may already have happened, inspect the destination first.

On rollback, block late writes, stop descendants and reconcile effects and charges before releasing reservations. Restore the last approved revision and verify it at the destination. Record external effects that restoring code leaves in place.
