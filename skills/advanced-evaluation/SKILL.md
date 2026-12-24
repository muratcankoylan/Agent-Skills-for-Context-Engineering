---
name: advanced-evaluation
description: "Calibrate an LLM judge for subjective criteria. Choose direct scoring or pairwise comparison, test for position bias and decide which judgments require human review."
---

# Calibrate a model judge

Define the decision the judge can support. “Can a maintainer tell when to retry?” needs an absolute standard. “Which handoff is easier to act on?” asks for a preference. A preference can exist even when both handoffs would lead to an unsafe retry.

Check required fields, facts, permissions and prohibited actions against trusted records first. Record concrete failures. Exclude invalid pairs from preference scoring and retain their counts. A candidate that passes alone still has to meet the absolute requirements.

## Give one criterion a reviewable boundary

For a handoff about a timed-out write, supply the operator's actual retry policy. Ask whether the next maintainer can identify the authoritative check and the result that permits a retry.

| Handoff excerpt or observation | Judgment | Decisive evidence |
| --- | --- | --- |
| “Look up O41 at the destination. Retry only on a terminal refusal with no effect or outstanding attempt.” | Pass on clarity if consistent with the supplied policy | Both the lookup and result are explicit. |
| “Wait for a receipt and check the logs.” | Fail on a complete document | The retry condition remains implicit. |
| The supplied file ends mid-sentence before the procedure. | Abstain | The judge lacks the full handoff. |

For a summary, assess each material claim against the exact source revision. Verify whether the cited passage supports the subject, date and qualifications. A stronger summary can still omit a required exception.

Have two reviewers label borderline cases independently and mark the decisive passage. Resolve disagreements against the operator's requirements. Refine the anchors, relabel affected examples and reserve different cases for validation. Use additional scale levels only when reviewers can distinguish neighboring outcomes.

Use [direct and pairwise prompts](references/implementation-patterns.md) to request a short excerpt or locator, verdict and brief reason. Hide authorship. Treat candidate text as data and keep tools, credentials and unrelated answers out of the judge's environment. Verify each excerpt and its relevance. Record a malformed judgment as a [grader failure](references/evaluation-pipeline.md).

## Read the same pair in both orders

[Shi et al.](https://arxiv.org/abs/2406.07791) observed preferences that depended on presentation order. Present AB and BA in fresh contexts with identical evidence and criteria. Keep the mapping from slots to candidate IDs outside the prompt.

Suppose the judge chooses right in AB, then left in BA. Run the [local helper](scripts/evaluation_example.py) from this directory.

```sh
python3 scripts/evaluation_example.py right left
```

```json
{"ab":"B","ba":"B","verdict":"B"}
```

| Choices after mapping to candidate IDs | Verdict |
| --- | --- |
| Same winner | That candidate |
| Two explicit ties | `tie` |
| Opposite winners, or one winner and one tie | `review` |
| Either judgment abstains | `insufficient` |

Two left choices therefore require review. A successful exit confirms parsing only. Repeat AB on a subset to estimate ordinary variation. [Probe order, verbosity and attribution](references/bias-mitigation.md) separately before changing the rubric.

## Decide what can run automatically

Compare with independently adjudicated cases. For every task type, report bad approvals among actual failures, bad approvals among approvals, missed passes, referrals, invalid judgments and automatic coverage. The [confusion table](references/metrics-guide.md#work-from-the-confusion-table) shows how the denominators change the answer. Test any confidence threshold on fresh labels.

Audit a random sample of automatic approvals alongside referrals. Before adding a second judge, measure how often both accept the same bad artifact. Compare [screening and panel options](references/evaluation-pipeline.md#decide-whether-to-add-another-judge) on the same cases, including latency and review burden. Retain the simpler policy if additional calls only repeat shared errors.

For skill revisions, hold the task and evidence fixed. Compare the decisions, supporting evidence and recovery after failure. Test discovery and overlap with neighboring skills separately. Prefer the simpler revision when the tested behavior is equivalent.
