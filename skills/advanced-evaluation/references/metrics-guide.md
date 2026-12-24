# Measures for a judge audit

Start with the error that changes a product decision. Keep one row per task, criterion, candidate pair, presentation order and replication. Count invalid judgments separately, even when a retry succeeds.

| Question | Measure | Limitation |
| --- | --- | --- |
| Can a pass be trusted? | Of automatic approvals with trusted labels, how many are correct? | Human review concentrated on suspect approvals biases this estimate. |
| How often are bad outputs approved? | Of independently labeled failures, how many did the system pass? | State whether the denominator includes cases sent to review. |
| Does the judge reproduce a preference? | Compare mapped candidate identities across swapped orders. Report two ties separately from matching winners. | Agreement alone cannot establish correctness. |
| Is the rubric ordinal? | Report a confusion table by level and the severity of disagreements. Weighted kappa can help when the cost of category distances is specified. | Rank correlation can remain high while the judge misses a release threshold. |
| How much work is automated? | Divide all valid automatic passes and failures by all eligible cases. Show abstentions, invalid runs and reviewer referrals separately. | Accuracy on easy automatic decisions can rise as coverage falls. |

For binary decisions define the positive class and show the underlying counts. Mark a statistic undefined when its denominator is zero. For comparisons, pair identical tasks and resample independent tasks or task families together. Repeated judgments of the same item do not increase the number of independent items.

## Work from the confusion table

Take automatic approval as positive. In this illustrative audit every eligible case has an independent label. A referral withholds approval and consumes review capacity.

| Human label | Automatic pass | Automatic fail | Referred | Total |
| --- | ---: | ---: | ---: | ---: |
| Pass | 36 | 4 | 10 | 50 |
| Fail | 4 | 12 | 4 | 20 |

- Among approvals, 36/40 were correct (precision). Four of 40 were wrong. Among actual failures, 4/20 were approved (false positive rate). Use the latter for a limit on bad cases escaping review.
- The system approved 36/50 eligible human passes (recall). Four were rejected and ten referred. If the metric concerns automatic decisions alone, disclose the narrower population.
- It decided 56/70 cases automatically, agreeing with humans on 48/56 of those. Track what happened to the fourteen referrals before claiming accuracy for the final service.

The harmonic mean of precision and recall, `2TP / (2TP + FP + FN)`, treats referrals of human passes as missed automatic approvals under this definition. Use it only if that trade makes sense. A severe false approval may independently block deployment. When labels come from oversampling referrals or rare errors, report each sampling stratum and use the intended population weights before pooling.

## Match the statistic to the decision

For two raters classifying the same items, show the entire table. Cohen's kappa is `(observed agreement - expected agreement) / (1 - expected agreement)`. Expected agreement sums the products of the raters' marginal shares for each label. If both always use the same one label, the denominator vanishes. A panel can appear to agree on a common category while missing every rare failure.

For ordered ratings, declare how a one-level miss compares with a two-level miss before using weighted agreement. For ranking candidates, compare ranks with Spearman correlation or count concordant and discordant pairs with Kendall’s tau-b when ties matter. A judge that adds one point to every rating can preserve every rank while admitting answers below the release threshold. Inspect actual threshold crossings. If two judges estimate a measured quantity, show signed error and absolute error in its original units even when linear correlation is high.

For preference tests, separate same-winner pairs, two explicit ties, tie versus winner, opposed winners and incomplete comparisons. Report counts before computing rates. Never score a disagreement as a correct tie just because the human reference is a tie.

For multiple labels per artifact, compute a confusion table for each label. Macro-F1 averages the individual F1 scores with the declared treatment of undefined labels. Micro-F1 pools true positives, false positives and false negatives before calculating F1. A common label can dominate the pooled result. Report support and missed cases for each critical label even when the aggregate is high.

## When probabilities are requested

Define what the probability predicts, such as agreement with an adjudicated human verdict on the same criterion. Save the raw estimate before observing the label. Use one set of tasks to fit a calibration rule, a separate held-out set to evaluate it and no overlap with rubric examples. For each probability band, report count, mean predicted probability and observed correctness. For a binary event, the Brier score is the mean squared difference between predicted probability and observed outcome.

A judge's self-rating, the average of two self-ratings and position consistency each describe different observations. None alone licenses a probability of correctness. Without representative labels, report the measurements available and mark calibration unverified.
