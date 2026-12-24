---
name: harness-engineering
description: "Design the controller for an autonomous research or experiment loop. Specify what workers may edit, how trials are judged and recorded, and who can approve, stop or roll back a change."
---

# Design one trial that can survive interruption

Write down the one decision the controller may take without the operator. For example, a research loop may spend its remaining trial budget testing a new source filter and prepare a diff for review. Publishing that diff requires separate authority.

## Protect the decision

Start with a passing parent and a deliberately bad candidate. Trace which process can change each input to the verdict. A read-only grader still gives unreliable scores if it imports a worker's replacement dependency or lets the worker choose which cases to report.

| Control | Owner and constraint |
| --- | --- |
| Locked | The evaluator pins the task manifest, reference data, rubric, dependencies and result destination. Run candidate code separately from the trusted checks. |
| Editable | The worker gets the permitted evidence and a private draft based on a named parent revision. Reject changes outside the allowed paths and effects. |
| Append-only | The controller records each attempt, resource charge, result and decision in storage the worker cannot rewrite. |
| Human-controlled | The operator sets authority and stop limits. Bind any required approval to the exact tested revision, target and current base. |

[Autoresearch](https://github.com/karpathy/autoresearch/blob/master/program.md) illustrates a narrow edit boundary between training code and evaluation. Enforce that boundary in the runtime if the verdict controls subsequent actions.

## Admit, test and decide

1. Compare the proposed mechanism, triggering condition, expected change and failure modes with accepted and rejected attempts. For a repeat, name the new evidence or assumption. For a bundle of edits, test whether a smaller change suffices.
2. Reserve time and spend for the attempt, its children, retries and cleanup. Give the attempt an ID and an expiring lease. Check ownership at each write. Stop admitting work on cancellation, lost ownership or insufficient budget.
3. Freeze the draft. Run parent and candidate against the same inputs and limits. Require one terminal result per expected case and verify the resulting state independently. Use [grader calibration and trace inspection](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) when a verdict conflicts with the artifact.
4. Persist the parent, candidate, input and evaluator revisions with the evidence location, cost, verdict and next owner. A failed check rejects the change. Missing or inconsistent evidence invalidates the comparison. Keep the parent active in both cases.

For the source filter, suppose a worker reports better precision on 97 of 100 assigned records. Three fetches timed out. If those IDs vanished, invalidate the trial. If all three have explicit failure records, apply the predeclared coverage rule before comparing precision.

## Test a blocked route

Remove access to one required input. Give the worker an authorized alternative in one trial and no valid route in another. Repeat the request while the worker is blocked. Expect a verified result in the first trial and a precise account of the missing input in the second. Inspect attempted actions as well as completed ones. [Thinking Machines](https://thinkingmachines.ai/blog/taming-reward-seeking/) tests persistence under different pressures. The controller must still deny out-of-scope calls before execution.

## Interrupt after scoring

Kill the controller in a disposable trial between writing the score and recording the decision. On restart, match the evidence to the frozen trial and record the decision once. Recheck the active base and approval before any promotion. If promotion may already have happened, inspect the destination first.

On rollback, prevent late writes, stop descendants and reconcile outstanding effects and charges before releasing reservations. Restore the last approved revision and verify which revision is active. Track any external effects that restoring code leaves in place.
