# A task brief and a pre-launch review

Copy the parts the assignment needs. Write each condition so another worker could test it using the listed inputs. Leave implementation choices open when they do not affect the result.

## Template

Take the time budget, escalation path and tool access from the assignment. Remove any unused clauses.

```text
Outcome
Produce [artifact] for [consumer]. It succeeds when [observable
condition] holds on [scope, data, version, units]. Preserve [invariants].
These plausible near misses fail [specific reason and example].
Define [ambiguous term] at [boundary case]. Decide what [empty input,
duplicates, missing rows or a zero denominator] means for this task.

Inputs and authority
Use [allowed records, tools and environment]. Leave [protected resources]
unchanged. External actions require [actual authorization]. If evidence
is missing, mark the affected claim unknown.
If independent validation matters, separate [permitted background]
from [withheld answers, examples and scores]. Report any exposure.

Optional delegation
Separate [independent questions] from [ordered dependencies].
Each worker receives [inputs, scope, permitted writes, budget] and returns
[artifact at revision, evidence, checks and unresolved gaps]. The owner
of [dependent work] verifies [named check] before consuming it.
Track distinct approaches, why they stalled and what would justify reopening one.

Optional checkpoint
After [expensive or irreversible boundary], persist [artifact revision,
verified checks, evidence locations, outstanding operations and next action]
in [authorized store]. On restart reconcile effects, verify the revision
and read remaining limits from the controller.

Verification
Run [independent check] against the final artifact. Inspect [likely failure].
A demonstrated violation blocks success. A missing mandatory result leaves
success unverified. Send actionable findings to the owner with the failed
check, acceptance condition and remaining retry budget.

Stopping
Continue while a permitted step can materially advance the goal.
Stop on verified success, cancellation, exhausted limits or a dependency
that prevents further authorized work. Incomplete returns identify verified
progress, the exact gap, pending effects and a safe next step.
```

## Before launch

- Try a degenerate output, such as an empty but valid file. Verify that the test rejects it when the task requires content.
- Ask whether each additional worker gets independent evidence, a separate work area or work on the critical path. Keep sequential steps together when coordination adds little.
- Match effort to uncertainty. Remove arbitrary waiting periods and unconditional promises of solvability.
- Give the controller the actual limits, permission checks and cancellation logic. The prompt tells the worker how to behave within them.

## Worked handoff for the importer

Assume the operator supplies an immutable reference export and workload. A benchmark worker needs a correct build. If the importer generates both its actual and its expected records, an identical defect can pass both sides of the comparison. Put the independent reference and the comparison program under reviewer control.

```text
Builder
Return the candidate revision, build command and executable location.
You may edit the importer. Leave the reference export and checker untouched.

Verifier
Run the supplied checker on that exact build and workload. Return the command,
exit status, observed and expected record counts, first differing record if
any, and the path to the complete comparison. Check order and multiplicity.
Report each check as passed, failed or unavailable.

Benchmark worker
Start only after the controller confirms a successful comparison and the
checker rejects the deliberately corrupted sample. Use the verified build.
If a required timing is missing or not finite, leave the speed claim open.
```

An actionable review finding could read “Build r8 drops the second occurrence of ID 17. The saved comparison shows a mismatch at row 41. Change only the importer. Return a corrected build and rerun the full comparison within the remaining attempt allowance.” Reopen timing only after the corrected build passes. A suggestion to rename an internal variable cannot block the same return unless naming is a stated requirement.

## Keep independent search useful

Ask workers to record the mechanism being tested, its strongest supporting observation and the first unresolved assumption before sharing conclusions. Two workers using different libraries to batch the same disk writes are testing one family of ideas. A worker testing whether parsing dominates the runtime is exploring a distinct bottleneck. Share the measurements once independent trials finish.

If the assignment asks for a novel approach, define which literature, previous attempts and evaluation answers the workers can see. A worker who saw the reference solution can still check an implementation against it. Record the exposure and exclude that run from claims of independent discovery. An auditor can also share the builder's blind spots. Include a check based on a trusted artifact or observation outside their exchange.

## Pre-launch evaluation rubric

For applicable rows, score 0 for missing evidence, 1 for an unresolved gap and 2 for a condition that survived the proposed counterexample. Use these as review notes. A score cannot certify a brief.

| # | Dimension | 2 means |
| --- | --- | --- |
| 1 | Success predicate | The reviewer can tell exactly which inputs must satisfy the requirement. |
| 2 | Definitions | Boundary cases such as empty input and legitimate duplicates have expected outcomes. |
| 3 | Near misses | A plausible but incorrect artifact fails a named check. |
| 4 | Auditor checklist | The reviewer tests domain failures, including an output verified by the same code that produced it. |
| 5 | Continued work | Every instruction to keep working includes a check that can stop a bad approach. |
| 6 | Return condition | The worker knows what counts as success and what to retain on cancellation, exhausted limits or a verified blocker. |
| 7 | Parallel search | Workers start independently. The owner records distinct ideas, why they stalled and when to share findings. |
| 8 | Reporting contract | Each reported result points to an artifact or observation from the run. |
| 9 | Independence | Workers know which sources and reference answers to withhold when testing independent discovery. |
| 10 | Controller | The runtime enforces deadlines, permissions and spending limits. |

## Additional checks for orchestrated runs

For a delegated run, trace the first failed handoff through to the final report.

- Does every delegated worker have a contract with named checks, and does downstream work wait for it?
- Does each mechanically checkable success condition have a runnable check?
- Does each blocking finding reach a named owner with evidence, acceptance criteria and a retry cap?
- Can that owner access the evidence and make the required repair within the remaining budget?
- Will the brief be judged across several runs, with at least one check that sits outside the model loop?

## Rehearse an interruption

Suppose a verifier approved build r8, then the builder changed the importer to r9 while a benchmark job on r8 was running. Restart the coordinator after the timing job finishes. A correct handoff preserves the r8 timing record, reports r9 as unverified and schedules a fresh comparison before benchmarking r9. If only the README changed and the tested build and all benchmark inputs are demonstrably identical, record that evidence before reusing results. Verify the identity of the actual build, including any version data embedded during compilation.

## Red-team pass

Give a fresh reviewer the brief and ask for the cheapest artifact that would pass without solving the problem. For a demonstrated gap, revise the outcome clause or add a check that rejects the example. Also test a valid boundary case so the new clause cannot silently narrow the original task. Stop when the reviewer can only reproduce known exclusions or the review budget runs out. Record any untested changes.
