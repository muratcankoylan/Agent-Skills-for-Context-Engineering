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
