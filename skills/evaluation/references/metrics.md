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

## Capture contract and migration

The previous demonstration echoed inputs and assigned default scores. The current `scripts/evaluator.py` replaces the simulated runner, heuristic rubric classes and production monitor with a local exact-text grader. Migrate callers by collecting real responses outside the grader and passing file paths to `grade(references, captures)` as Python `Path` objects or to the CLI. Existing demo outputs are unsuitable as a baseline.

- Each line of the trusted case file has string fields `id` and `expected`. Use a unique, opaque ID. The expected answer must contain non-whitespace text.
- Each line of the separate capture file has string fields `id` and `output`. Capture the actual response verbatim. The grader compares decoded strings exactly, including case and whitespace. For tasks where empty answers are valid, define another grader.
- Empty capture files produce one missing result for every expected case. Duplicate fields, duplicate IDs, unknown IDs, malformed records and empty reference sets invalidate grading.
- Exit code 0 means every case passed. Code 1 means the report contains a blank, mismatch or missing answer. Code 2 means invalid input or invocation. The report contains expected IDs and decisions only. The helper cannot verify the origin of the captures.

Keep the task revision, model, condition, replicate, trace pointer and capture method in a separate run record. Never turn a production monitoring request into permission to collect user content. Prefer aggregate operational counts. Restrict detailed reviews to approved samples and keep untrusted traces separate from instructions.

## Compare matched trials

For each task, calculate the fraction of planned attempts that met every required condition. Preserve failure categories. If the harness lost records, describe the missingness and repair collection before making a quality claim.

Pair baseline and candidate by task and starting state. Show the cases both solved, neither solved, only the baseline solved and only the candidate solved. For repeated attempts, compute the candidate minus baseline success fraction within each task first. Report how tasks or strata are weighted. For uncertainty, resample paired tasks together, grouping related variants under the original task. A tiny or convenience sample supports a case report, regardless of how many times you repeat each case.

Specify whether deployment requires success on the first try, success at least once within a retry budget or consistent success on every attempt. Report cost across all attempts, including unsuccessful ones. Compare total resources across workers and elapsed time on the critical path separately.

## Diagnose an unexpected delta

Inspect a newly failing case and a newly passing one. Replay their captures through both grader revisions. A changed verdict for the same artifact indicates a measurement change. If candidate behavior changed, reproduce it on a fresh case, then add a regression test for the failure mechanism. For monitoring, distinguish shifts in task mix, missing telemetry and evaluator revisions from changes to the agent itself.

## Example of a grader change

In the collection's December 2026 dispatch exercise, all five workers returned the right receipt numbers as integers. The task allowed this. The original grader expected strings. Correcting that one comparison changed five failures to passes without changing a single answer. Keep the original grade and the revised grade, then test near misses such as a receipt from a different account. The control succeeded too, so the exercise supplies no evidence that adding a skill improved task success.

An independent catalog exercise found 65 primary choices in 69 forced selections for both revisions. The expanded catalog also selected all 12 specialists and declined all 12 ordinary requests in a separate mixed batch. These were single-session observations on public development examples. A host with implicit discovery may behave differently.

A separate controller-writing exercise returned the same verdict for all three implementations. Each passed seven of ten variants on the original key and all ten after review. The key treated a finished read as uncertain when a known revision had already invalidated it. A pending notification still needed reconciliation. Look for a shared grader error when independent implementations agree on the same unexpected result.
