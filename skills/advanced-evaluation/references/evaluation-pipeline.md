# Route failures without hiding them

Keep task, artifact revision, evidence revision, rubric version, judge model, order, raw verdict and validation status together. Do not include candidate authorship in the judge prompt.

| Observation | Record | Next action |
| --- | --- | --- |
| Candidate fails a required schema or violates scope | Invalid candidate and failed requirement | Return the concrete failure. Skip preference scoring for this pair. |
| Judge times out or emits an invalid choice | Grader failure | Preserve the failed attempt. Retry only within a declared budget, otherwise leave the decision unresolved. |
| An excerpt cannot be found in its candidate | Unverified evidence | Inspect the original artifact and presentation. Regrade affected cases after correcting the error. |
| Either order abstains | Insufficient evidence | Identify the missing input or request a reviewer. |
| Both valid orders map to the same winner | Stable preference | Apply the agreed decision policy for this criterion. |
| Both orders explicitly tie | Equivalent under this criterion | Preserve the tie. Both could still be unacceptable on an absolute scale. |
| One tie and one winner, or opposite mapped winners | Unstable comparison | Route to review. Preserve both observations. |

Retain sufficient authorized evidence to replay disputed cases. Before automating decisions again after a rubric change, check held-out examples, previously missed failures and a sample of prior automatic approvals. Reassess both baseline and candidate with the same rubric.

## Audit a changed skill

Use a request that requires the skill, a neighboring task and an ordinary request that should proceed unaided. First compare selection with only the installation metadata exposed. Separately supply each version to a worker with the same starting artifacts. Preserve the actual inputs, resulting artifacts and failures.

For each eligible pair, ask whether the worker reached the supported decision and retained the necessary exception. If both versions pass, compare recovery from an interrupted step. Check whether the revision draws in unrelated tasks or duplicates an existing skill. Use simplicity as a tie-breaker only after the behavior and evidence checks. Record what changed in each case so the maintainer can verify the preference.

## Decide whether to add another judge

Freeze an adjudicated set with routine outputs, close calls, ties and missing evidence. Compare complete decision policies on that same set, including cost, review volume and elapsed time. Specify the maximum tolerated rate of missed critical defects before selecting a policy.

| Policy | Run it this way | Test that could rule it out |
| --- | --- | --- |
| Single judge | Validate the output and send unresolved cases to review. | Inspect confident approvals for a shared misreading of the criterion. |
| Cheap screen followed by a specialist | Choose the referral threshold on development data. During validation, run the specialist on a random sample of cases that passed the screen too. | A defect the screen repeatedly passes will never reach a specialist who sees only referrals. |
| Independent panel | Give each judge the same blinded inputs in a fresh context. Collect decisions before showing any other verdict. Declare how disagreement and missing votes affect the final action. | Cross-tabulate misses by case. If every judge relies on the same wrong reference, adding votes cannot resolve the error. |

Suppose the first judge approves an unsupported retry and the second requests review. A policy requiring agreement can catch that error. Repeat with the destination receipt omitted from both inputs. If both judges still approve, require a verified receipt at the input boundary before evaluating the wording again. This failure needs a data check.

When a judge revision changes, replay the same saved inputs under both versions. Compare the criterion, supporting excerpt, decision and referral separately. If the new judge now rejects legitimate short answers, add an equally informative short and long pair to the bias probe. Preserve the original validation set for comparison and reserve fresh cases before tuning again.
