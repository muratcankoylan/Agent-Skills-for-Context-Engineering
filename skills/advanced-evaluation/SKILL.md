---
name: advanced-evaluation
description: "Calibrate an LLM judge for subjective criteria. Choose direct scoring or pairwise comparison, test for position bias and decide which judgments require human review."
---

# Calibrate a model judge

Choose one decision the judge can support. “Which handoff is easier to act on?” asks for a preference. “Can the next operator resume safely?” requires an absolute standard. Both handoffs can fail it.

Check required fields, factual constraints and prohibited actions against the trusted record first. Record any failure and skip preference scoring for invalid pairs. Hide authorship and keep tools, credentials and reference answers unrelated to the criterion out of the judge's environment.

## Write a criterion a reviewer can dispute

Give the judge the task, the relevant evidence and the candidate as data. Ask for a short supporting excerpt or a precise reference, the verdict and the reason. Verify the reference exists and supports the verdict. Treat a malformed judgment as a [grader failure](references/evaluation-pipeline.md).

For a release handoff, assess whether a maintainer can decide when to retry.

- **Pass** if the handoff names the authoritative check and the result that permits a retry.
- **Fail** if a complete handoff says only “check the logs” or leaves the retry condition implicit.
- **Abstain** if the supplied handoff was truncated before the decision.

Use [direct and pairwise prompt examples](references/implementation-patterns.md) to specify the response format. Fit the rubric on reviewed examples. Reserve separate cases for validation.

## Read the same pair in both orders

[Shi et al.](https://arxiv.org/abs/2406.07791) observed preferences that depended on presentation order. Present AB and BA in fresh contexts with identical instructions and evidence. Keep the mapping between displayed slots and candidate IDs outside the prompt.

Suppose the judge picks the right slot in AB and the left slot in BA. Reconcile those captured choices with the [local helper](scripts/evaluation_example.py) from the skill directory.

```sh
python3 scripts/evaluation_example.py right left
```

```json
{"ab":"B","ba":"B","verdict":"B"}
```

Two left choices produce `review`. A tie and a winner also need review. Two ties preserve the tie. Either abstention yields `insufficient`. A successful script exit only confirms that the inputs parsed.

Repeat AB on a subset to distinguish ordinary variation from [order sensitivity](references/bias-mitigation.md). Check whether adding empty prose or revealing authorship changes preferences.

## Decide what can run without review

Against independent human labels, report false approvals, missed passes, abstentions, invalid judgments and automatic coverage by task type. Audit a random sample of automatic approvals as well as escalations. For a confidence threshold, [test probability calibration](references/metrics-guide.md) on fresh labels. Agreement across orders alone cannot establish correctness.

For competing skill revisions, hold the request and evidence fixed. Compare the decisions each produced, factual support and recovery after a failure. Test discovery and overlap with adjacent skills separately. Prefer the simpler revision when behavior is equivalent.
