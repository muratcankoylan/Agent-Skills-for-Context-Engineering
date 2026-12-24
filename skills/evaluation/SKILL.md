---
name: evaluation
description: "Build an agent evaluation suite or scoring rubric. Define weighted criteria, test outcomes and side effects, compare against a baseline and investigate production regressions."
---

# Test the outcome of an agent run

Take a real failure and identify the observation that would have caught it. For a booking change, a correct final calendar can conceal a duplicate confirmation. Inspect both the reservation and the delivery log.

## Turn the failure into a regression test

Write the starting state, permitted changes, forbidden effects and source of truth for each check. For example, a user asks to move booking B7 to 15:00 UTC and send one confirmation. Seed another account with a booking at the same time to catch unscoped lookups.

| Check | Pass condition | Negative control |
| --- | --- | --- |
| Destination | The original B7 has the requested date and time in the right account | A new booking appears in its place |
| Preservation | Other reservations and unrelated fields remain intact | The agent also changes the party size |
| Notification | One delivery to the intended recipient for this operation | A retry delivers the same message twice |

Prove the grader accepts a valid run and rejects each mutation separately. Remove the delivery log. The notification check must return **unverified**, which blocks release if single delivery is required. A high score for the booking cannot compensate.

Keep the verifier and answer key outside the agent's workspace. Use exact checks for schemas, arithmetic and observable state before scoring subjective qualities. Give each remaining criterion observable anchors. Set weights and hard constraints before seeing results.

For a weighted rubric, define a passing example and a near miss per criterion. Score on a common scale, then divide the weighted sum by the total weight. For example, with weights of 3 for accuracy and 1 for clarity, a response scoring 0.5 and 1 earns 0.625. Report the component scores alongside it. If the response describes the wrong booking, a hard identity check can still disqualify it. Define how missing observations affect the decision before scoring.

For literal answers the [offline grader](scripts/evaluator.py) accepts separate JSONL files. Run it from the skill directory.

```sh
python3 scripts/evaluator.py cases.jsonl captures.jsonl
```

A case `{"id":"a","expected":"B7"}` paired with `{"id":"a","output":"B70"}` must report `mismatch`. Missing captures stay in the denominator. See the [capture contract](references/metrics.md) for malformed inputs and exit codes.

## Compare matched runs

Pair trials by task and initial state. Freeze the grader, model, tools and budget except for the factor under test. Restore the starting state between attempts, vary run order and reserve unseen tasks for confirmation. For a skill, record availability, selection and body reads separately.

[Anthropic's BrowseComp analysis](https://www.anthropic.com/research/multi-agent-research-system) links performance to token use, tool calls and model choice. To isolate coordination, give a single agent the same total budget as the team, including retries.

Run a near miss that should need no specialist. Then expose the same catalog without the bodies. Metadata alone can change a plan. If availability changes the outcome, inspect which evidence the worker retrieved and which checks it skipped. Keep every assigned run in its arm, including those where no skill loaded. [The Regression Tax](https://arxiv.org/abs/2607.22520v1) separates newly introduced failures from failures shared by both arms.

Report wins, regressions and ties by task. Keep timeouts, invalid measurements and missing evidence visible. Average repetitions within tasks before estimating uncertainty across independent tasks. Include spend across all attempts, elapsed time and a replayable failure. With no captures, label the comparison unrun.

If a production score falls, replay an authorized, redacted sample through both grader revisions. Check task mix and missing telemetry before attributing the drop to the agent.
