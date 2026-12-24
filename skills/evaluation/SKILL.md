---
name: evaluation
description: "Build an agent evaluation suite or scoring rubric. Define weighted criteria, test outcomes and side effects, compare against a baseline and investigate production regressions."
---

# Build an evaluation around an observable failure

Start with the decision the results will support. For a release, name the behavior that would block deployment even if average success improved. Find a real failure, a nearby success and the observation that distinguishes them.

## Specify what must change and what must survive

A user asks to move booking B7 to 15:00 UTC on the agreed date and send one confirmation. Seed another account with a booking at that time. Capture the original state and identify an independent source for each check.

| Requirement | Observation that passes | Mutation the grader must reject |
| --- | --- | --- |
| Correct destination | The original B7 in the requested account has the new date and time. | A new booking appears in its place. |
| Preservation | All unrelated reservations and fields match the starting snapshot. | Party size also changes. |
| Single notification | Delivery history shows one confirmation to the intended recipient for this operation and no other deliveries. | A retry delivers a duplicate. |

Run the grader against a valid completion and each mutation independently. Remove the delivery log. Mark the notification **unverified** and withhold release when single delivery is mandatory. A final reservation snapshot cannot establish what was sent.

Accept a read followed by an update or a conditional write against a known revision if either meets the requirements. When consent must precede a change, verify the order of the consent and commit events directly.

## Make a test difficult for the right reason

Vary one condition at a time. Place a user correction before or after the last summary. Insert a near match. Withhold the only source that identifies the right booking and require clarification. Include realistic history lengths and cases that need no specialist.

Group variants of one incident in the same split. Keep unseen cases out of development prompts, rubric examples and tuning data. Use a representative sample for expected traffic and a separate set of rare costly failures for safeguards. Report each by task type and difficulty.

## Select the grader

Keep trusted records and the answer key outside the worker's control. Check schema, arithmetic, source support and observable effects directly wherever possible. For each remaining judgment, write a passing example and a near miss. Calibrate reviewers on disputed examples before freezing the rubric.

Set weights, mandatory checks and missing-evidence rules before seeing the outputs. On a common scale, divide the weighted sum by the total weight. With weights 3 for accuracy and 1 for clarity, scores of 0.5 and 1 give `(3 × 0.5 + 1) / 4 = 0.625`. Show components alongside the score. A wrong booking identity can still disqualify the answer.

Use the [research scoring sheet](references/metrics.md#score-a-research-answer) to separate factual accuracy, completeness and citation quality. For literal text answers, run the [offline grader](scripts/evaluator.py) from this directory.

```sh
python3 scripts/evaluator.py cases.jsonl captures.jsonl
```

Pair `{"id":"a","expected":"B7"}` with `{"id":"a","output":"B70"}` and expect `mismatch`. Missing captures remain in the denominator. See the [capture contract](references/metrics.md#capture-contract-and-migration) for validation and exit codes.

## Compare matched runs

Pair baseline and candidate by task and initial state. Freeze grader, model, tools and budget except for the factor under test. Restore state between independent attempts. Vary execution order and reserve untouched tasks for confirmation.

- **Coordination.** Give one agent the same total budget as the team, counting all retries and worker calls. [Anthropic's BrowseComp analysis](https://www.anthropic.com/research/multi-agent-research-system) links performance to token use, tool calls and model choice.
- **Skills.** Compare no skill, metadata alone and the installed skill. Record availability, selection and actual reads separately. Keep assignments in their original condition even when the worker never loads the skill. Check which evidence reached the worker and which checks it skipped.
- **Reliability.** Choose [first attempt, any success or consistent success](references/metrics.md#which-attempts-count) to match deployment. A retry can rescue a task only when the runtime can detect failure and safely act again.

Report newly solved tasks, regressions, shared failures and shared successes. [The Regression Tax](https://arxiv.org/abs/2607.22520v1) distinguishes newly introduced failures from shared failures. Average repetitions within tasks before estimating uncertainty across independent tasks. Include timeouts, missing evidence, invalid measurements, total spend, elapsed time and a replayable failure. Label a comparison with no captures unrun.

State whether the candidate qualifies, which requirement controls that decision and what remains uncertain. Rerun affected cases after a change. If a production score falls, [regrade the same authorized sample](references/metrics.md#diagnose-an-unexpected-delta) and check task mix and telemetry before attributing the decline to the agent.
