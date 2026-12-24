# Measures for a judge audit

Start with the error that changes a product decision. Keep one row per task, criterion, candidate pair, presentation order and replication. Count invalid judgments separately, even when a retry succeeds.

| Question | Measure | Limitation |
| --- | --- | --- |
| Can a pass be trusted? | Of automatic approvals with trusted labels, how many are correct? | Human review concentrated on suspect approvals biases this estimate. |
| How often are bad outputs approved? | Of independently labeled failures, how many did the system pass? | State whether the denominator includes cases sent to review. |
| Does the judge reproduce a preference? | Compare mapped candidate identities across swapped orders. Report two ties separately from matching winners. | Agreement alone cannot establish correctness. |
| Is the rubric ordinal? | Report a confusion table by level and the severity of disagreements. Weighted kappa can help when the cost of category distances is specified. | Rank correlation can remain high while the judge misses a release threshold. |
| How much work is automated? | Divide accepted automatic decisions by all eligible cases. Show abstentions, invalid runs and reviewer referrals separately. | Accuracy on easy automatic decisions can rise as coverage falls. |

For binary decisions define the positive class and show the underlying counts. Mark a statistic undefined when its denominator is zero. For comparisons, pair identical tasks and resample independent tasks or task families together. Repeated judgments of the same item do not increase the number of independent items.

## When probabilities are requested

Define what the probability predicts, such as agreement with an adjudicated human verdict on the same criterion. Save the raw estimate before observing the label. Use one set of tasks to fit a calibration rule, a separate held-out set to evaluate it and no overlap with rubric examples. For each probability band, report count, mean predicted probability and observed correctness. For a binary event, the Brier score is the mean squared difference between predicted probability and observed outcome.

A judge's self-rating, the average of two self-ratings and position consistency each describe different observations. None alone licenses a probability of correctness. Without representative labels, report the measurements available and mark calibration unverified.
