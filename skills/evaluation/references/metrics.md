# From a run to a release decision

## Select a grader per requirement

| Requirement | Check | Near miss to test |
| --- | --- | --- |
| Exact identifier | Compare the entire returned identifier with a trusted value | Extra digit or wrong namespace |
| Correct state change | Diff the relevant entities and preserve unrelated records | Right content in the wrong account |
| No duplicate effect | Count committed effects by operation and inspect attempts | Two receipts followed by a compensating deletion |
| Faithful summary | Check each material claim against its source revision and status | A proposal reported as approved |
| Useful explanation | Apply a task-specific rubric with reviewed boundary examples | Accurate prose omitting the required action |

Use gates for required outcomes. For softer criteria, anchor each level in observable differences, score each dimension separately and document any weights. Define handling of unavailable evidence before computing an aggregate. An unobservable requirement remains unresolved.

## Score a research answer

Suppose a user requests both the default timeout and the effective timeout for a particular build. The manual lists 30 seconds. The deployed configuration sets 45. A trace ends after 30 seconds without naming the cause.

First check the build, units and scope. Treat a fabricated citation or a wrong effective value as a blocking error if the answer will configure a client. For an explanatory report, a scoring sheet can separate these observations.

| Dimension | Count | Diagnostic case |
| --- | --- | --- |
| Factual accuracy | Supported factual claims divided by claims made | Reporting both values correctly and asserting that the timeout caused the trace to end adds an unsupported third claim. |
| Completeness | Required answers supplied correctly divided by required answers | Giving only the correct default covers one of two requests even if every stated fact is true. |
| Citation support | Claim and source pairs for which the cited passage supports the assertion, divided by pairs supplied | The manual establishes the default. Citing it for the effective value fails even if the number happens to match. |
| Citation coverage | Material claims with at least one supporting citation divided by material claims | Removing a wrong citation can improve citation support while leaving a claim uncovered. |
| Source fitness | Check authority, effective revision and independence for each decision | A mirror of the manual adds no evidence about the deployed build. |

Decide how to split compound claims and which ones matter before scoring. Mark an empty denominator undefined. An empty answer has zero completeness here. Rate an explicit refusal separately when the required evidence is unavailable. Record disputed labels and resolve them against the source before using them as targets.

If readability matters, give reviewers concrete anchors. A maintainer can immediately pick out the effective value and its scope in a fully usable answer. A partly usable one makes them infer which value applies. A misleading one labels the default as deployed. Calibrate on disagreements before scoring the test set. Report latency and cost per verified result alongside these dimensions. Charging for every extra lookup as an error can discourage necessary verification.

## Capture contract and migration

Collect real responses outside the grader. Pass file paths to `grade(references, captures)` as Python `Path` objects or to the CLI. The local exact-text grader replaces the earlier simulated runner, heuristic rubric classes and production monitor. Discard old demonstration scores as a baseline because the demonstration echoed its inputs and assigned default scores.

- Each line of the trusted case file has string fields `id` and `expected`. Use a unique, opaque ID. The expected answer must contain non-whitespace text.
- Each line of the separate capture file has string fields `id` and `output`. Capture the actual response verbatim. The grader compares decoded strings exactly, including case and whitespace. For tasks where empty answers are valid, define another grader.
- Empty capture files produce one missing result for every expected case. Duplicate fields, duplicate IDs, unknown IDs, malformed records and empty reference sets invalidate grading.
- Exit code 0 means every case passed. Code 1 means the report contains a blank, mismatch or missing answer. Code 2 means invalid input or invocation. The report contains expected IDs and decisions only. The helper cannot verify the origin of the captures.

For example, save the following two lines as `cases.jsonl` in a scratch directory.

```jsonl
{"id":"a","expected":"B7"}
{"id":"b","expected":"B9"}
```

Save the following line as `captures.jsonl`.

```jsonl
{"id":"a","output":"B70"}
```

Pass both paths to the grader. It reports `mismatch` for a, `missing` for b and exits 1. Add a second capture of a instead of supplying b and the duplicate invalidates the batch with exit 2. Supply one exact answer per case to verify the positive path.

Keep the task revision, model, condition, replicate, trace pointer and capture method in a separate run record. Never turn a production monitoring request into permission to collect user content. Prefer aggregate operational counts. Restrict detailed reviews to approved samples and keep untrusted traces separate from instructions.

## Compare matched trials

For each task, calculate the fraction of planned attempts that met every required condition. Preserve failure categories. If the harness lost records, describe the missingness and repair collection before making a quality claim.

Pair baseline and candidate by task and starting state. Show the cases both solved, neither solved, only the baseline solved and only the candidate solved. For repeated attempts, compute the candidate minus baseline success fraction within each task first. Report how tasks or strata are weighted. For uncertainty, resample paired tasks together, grouping related variants under the original task. A tiny or convenience sample supports a case report, regardless of how many times you repeat each case.

If the control solves every case, check whether the questions supplied the information the agent usually has to find. In a development review, a worker without skills matched all 24 short cases, as did the preview and the specific revision tested in that review (claim-eval-retention-pilot). Asking a worker to build a handoff using the actual documented fields exposed a mismatch the short questions missed. Preserve the easy cases for regression testing and add an exercise that requires the missing work.

Specify whether deployment requires success on the first try, success at least once within a retry budget or consistent success on every attempt. Report cost across all attempts, including unsuccessful ones. Compare total resources across workers and elapsed time on the critical path separately.

### Same average, different release decision

Suppose two versions each solve four of six tasks on the first try. Record the pair for every assignment.

| Baseline | Candidate | Task IDs | Investigate |
| --- | --- | --- | --- |
| Pass | Pass | A, B, C | Confirm both reached the intended state. |
| Pass | Fail | D | Candidate sent a duplicate confirmation. |
| Fail | Pass | E | Candidate resolved an ambiguous account correctly. |
| Fail | Fail | F | Neither recovered the updated booking time. |

The aggregate change is zero. One of the four previously passing tasks regressed, and one of the two previously failing tasks improved. If the duplicate is prohibited, block this candidate and preserve E as a case for the next repair. An unobserved delivery on D would leave it unverified instead of establishing a duplicate. Keep both categories visible whenever verified completion is required.

For a small collection like this one, show the rows. To plan a larger comparison, use a pilot to estimate how often the versions disagree within each task family. Size the independent sample for the smallest decision-relevant effect and uncertainty you can tolerate. Repeating A cannot supply new coverage of D.

## Which attempts count?

Use the observed sequence of attempts, with the environment reset for each independent replay. The following example has two equally weighted tasks. A 1 means every required check passed.

| System | Task A | Task B | Mean over attempts | First attempt | At least one of four | All four |
| --- | --- | --- | --- | --- | --- | --- |
| Parent | 1000 | 1111 | 5/8 | 2/2 | 2/2 | 1/2 |
| Revision | 0110 | 1110 | 5/8 | 1/2 | 2/2 | 0/2 |

The mean hides a regression on B. A second try rescues A only if the system can recognize failure, has budget left and may safely retry. For a real retry policy, replay its stopping rule with the information available at each step. A hidden answer key cannot select the winning production response. A later correct result never erases a prohibited earlier effect.

For unequal repeat counts, report the mean of per-task fractions and the weighting used. For example, nine successes in nine runs on a routine task and zero in one on a difficult task gives 90% across runs and 50% with equal task weights. Neither describes expected traffic without an explicit workload mix.

## Diagnose an unexpected delta

Inspect a newly failing case and a newly passing one. Replay their captures through both grader revisions. A changed verdict for the same artifact indicates a measurement change. If candidate behavior changed, reproduce it on a fresh case, then add a regression test for the failure mechanism. For monitoring, distinguish shifts in task mix, missing telemetry and evaluator revisions from changes to the agent itself.

For example, split live outcomes by tool version and conversation length. Compare the same strata over time, then recompute both periods with a common traffic mix. A drop that disappears under fixed weights points to a mix change. If a slice disappears because its logger failed, its success rate is unknown. Restore observation before drawing that conclusion. Pin a redacted instance of each confirmed failure as a regression case and keep an independent sample for estimating prevalence.

For routine monitoring, keep the workload sample separate from known regression cases. Trigger a replay when a model, tool, prompt or context policy changes. Inspect a random sample of apparent successes as well as failures, since a silent grading error can make an entire category look healthy. When labels or criteria change, version the grader and recompute comparable history where authorized.

## Example of a grader change

In the collection's December 2026 dispatch exercise, all five workers returned the right receipt numbers as integers. The task allowed this. The original grader expected strings. Correcting that one comparison changed five failures to passes without changing a single answer. Keep the original grade and the revised grade, then test near misses such as a receipt from a different account. The control succeeded too, so the exercise supplies no evidence that adding a skill improved task success.

An independent catalog exercise found 65 primary choices in 69 forced selections for both revisions. The expanded catalog also selected all 12 specialists and declined all 12 ordinary requests in a separate mixed batch. These were single-session observations on public development examples. A host with implicit discovery may behave differently.

A separate controller-writing exercise returned the same verdict for all three implementations. Each passed seven of ten variants on the original key and all ten after review. The key treated a finished read as uncertain when a known revision had already invalidated it. A pending notification still needed reconciliation. Look for a shared grader error when independent implementations agree on the same unexpected result.
