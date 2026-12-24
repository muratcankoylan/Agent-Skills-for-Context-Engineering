# Calibrate a response judge

Start with a decision and the cost of a mistake. A support team may care more about approving a wrong answer than sending one extra answer for review. Check deterministic requirements first. If an order ID is wrong, a clear explanation cannot make the answer usable.

## Choose a comparison

Use a reviewed reference when the correct answer can be established. Ask for [direct scoring](../../tools/evaluation/direct-score.md) when a single answer must meet a defined level, and [pairwise comparison](../../tools/evaluation/pairwise-compare.md) when choosing between two eligible answers. A preference between two poor answers leaves the absolute quality unresolved.

Collect independent human labels before showing reviewers the model's judgment. Measure disagreement between reviewers and adjudicate borderline cases. Compare a classifier, a simple rule or human review on the same records and include any referrals in the workload.

## Check the errors that matter

| Outcome | What to measure |
| --- | --- |
| Binary approval | Count false approvals among known failures and incorrect outcomes among approvals. The denominators answer different questions. Report precision, recall and F1 with the class definition. |
| Agreement | Inspect the confusion matrix and label prevalence alongside Cohen's kappa. |
| Ordered ratings | Compare ranks using Spearman's rho or Kendall's tau. Inspect threshold crossings because a consistent offset can preserve rank. |
| Pairwise preference | Report decisions, ties, disagreements and malformed results separately. Inspect the paired verdicts after reversing order. |

Hide author and model identities when possible. Swap presentation order, vary length while preserving content, then change one consequential claim while preserving style. If the judge responds to verbosity or origin, test a change to the rubric or examples on separate cases. Additional judges can share the same error. Measure what another judgment adds before paying for it.

For deployment, follow the [calibration procedure](../../../../skills/advanced-evaluation/SKILL.md) and retain the criterion, example, observed error and revision that corrected it.
