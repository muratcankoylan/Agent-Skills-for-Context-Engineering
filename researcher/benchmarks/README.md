# Researcher benchmarks

Use [the evaluation plan](PLAN.md) to distinguish package checks, routing, effectiveness and composition. The [SDK runner](sdk-runner/README.md) supports offline plans and authorized live routing. The [effectiveness suite](effectiveness/README.md) grades independently captured answers.

Install the [development requirements](../../requirements-dev.txt) first. From the repository root, run `python3 researcher/scripts/run_benchmarks.py --json` to check repository structure, routing fixture integrity and the adversarial fixtures. Use `--record` only to append an operational result to local benchmark history. Automated checks can challenge a scoring decision given a recorded judgment. Whether that judgment is justified still needs review.

## Reproduce a finding

| Question | What to inspect |
| --- | --- |
| Can the host install the skill with its dependencies? | Run `python3 researcher/scripts/package_skills.py`. The verifier opens the extracted copy. |
| Which requests confuse two skills? | Read the [router comparisons](router/results-published/README.md). Preserve the fixture and seed when comparing descriptions. |
| Does the example work with its real helper? | [The handoff review](effectiveness/retention/README.md) describes how a type mismatch caused a valid reply to be ignored. |
| Could the answer key be wrong? | [The controller study](effectiveness/controller/README.md) keeps both keys and the original answers. |
| Could a worker report success and still duplicate a notification? | [The recovery exercise](effectiveness/recovery/README.md) replays callback traces against an in-memory destination. |

Regrading a capture tests the interpretation of an earlier attempt. A new attempt requires a fresh workspace, an assigned candidate and a record of what the agent actually did. Follow the [evaluation plan](PLAN.md) before drawing conclusions about effectiveness.
