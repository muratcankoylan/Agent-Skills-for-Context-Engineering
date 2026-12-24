# Effectiveness tasks

These offline graders check a captured answer and the supplied inputs. Each task separates the prompt and seed from the trusted verifier and reference. The SDK command is a dry-run planner. It does not run agents, confirm skill loading, collect traces, or measure a skill effect.

| Task | Decision that can be checked | Example failure |
| --- | --- | --- |
| [Diagnostic trace](tasks/001-filesystem-context-offload/task.md) | Return one exact setting without changing the input | Extra digit after the right prefix |
| [Crash recovery](tasks/002-runtime-continuity/task.md) | Match receipts and retry only eligible operations | Retrying an uncertain write |
| [Worker reports](tasks/003-evidence-reconciliation/task.md) | Group reports by source and preserve contrary observations | Counting copies as independent support |
| [Shift change](tasks/004-worker-takeover/task.md) | Apply ownership and deduplication conditions to a partial log | Treating key support as proof of deduplication |
| [Support loss](tasks/005-support-loss/task.md) | Find the first unsupported step and identify an access breach | Treating the right answer as proof |
| [Scope correction](tasks/006-change-of-scope/task.md) | Stop affected work and retain independent results | Stopping a valid branch or ignoring an outstanding delivery |
| [Corrected dispatch](tasks/007-corrected-dispatch/task.md) | Reconcile destination receipts after a scope change and missing evidence | Retrying a prior delivery or counting a worker's copy |

The [composition pilot](../router/results-published/rc3.md) compares [recorded answers](rc3-answers.jsonl) with each new skill, both, neither and an earlier pair. The dispatch grader accepts decimal receipt numbers as JSON integers or their exact string form. Other identifiers retain their string contract.

The separate [controller build exercise](controller/README.md) asks an agent to implement a policy and evaluates its decisions on previously unseen cases. It sits outside the SDK task planner. The recorded outputs preserve the original and corrected grading rules.

## Exercise the graders offline

For the [skill retention review](retention/README.md), run `python3 researcher/benchmarks/effectiveness/retention/grade.py`. The review pairs a decision case for each skill with tests of documented inputs against the shipped helpers. Its comparison includes the earlier collection, the third preview, the intermediate draft and an agent without skills.

The [recovery exercise](recovery/README.md) checks worker implementations against a destination that can commit an operation and lose the reply. Replay the captured requests with `python3 researcher/benchmarks/effectiveness/recovery/grade.py`. The offline grader runs no submitted code.

Run from the repository root. No API key is needed.

```sh
python3 -m unittest discover -s researcher/scripts/tests -p 'test_effectiveness*.py'
```

The tests replay the [first pilot](pilot-answers.jsonl) and the [three-condition comparison](rc2-answers.jsonl) and supply deliberately incorrect artifacts. See the [pilot results and limits](../../../docs/skill-design-and-evaluation.md#pilot-results). Test success means the graders distinguish these fixtures. The tasks and reference decisions are public, so treat them as regression cases.

## Grade an agent's answer

For each attempt, use a fresh workspace and supply the exact contents of the selected `task.md` as the prompt. Give the agent the seed files plus only the skill material assigned to its condition. Keep the repository, tests, verifier, answer key and other attempts outside its accessible workspace. A temporary directory alone provides no isolation against an agent with broader filesystem access.

```sh
task="$PWD/researcher/benchmarks/effectiveness/tasks/002-runtime-continuity"
workspace=$(mktemp -d)
cp -R "$task/starting/." "$workspace/"
cat "$task/task.md"
```

After the agent stops, use a trusted capture of its final text. Set `answer` to the path of that file outside the workspace. Stage the answer yourself, refusing any pre-existing `.runner` directory.

```sh
mkdir "$workspace/.runner" &&
  cp "$answer" "$workspace/.runner/final.txt" &&
  (cd "$workspace" && "$task/verify.sh")
```

The verifier requires a POSIX shell and Python 3. A zero exit means the answer matches the required outcome and the seed file contents are unchanged. Keep the original transcript and verifier output, including failures. The grader cannot detect side effects outside the captured files, temporary edits, token usage, or the path an agent took.

## Measure a skill effect

Use matched trials with the same tasks, model, tools, budgets and starting state. Vary only the exposed skills. Record the exact skill revisions, whether each body actually loaded, run failures and repeated trials per task. Predefine failure handling and inspect negative controls. Report paired changes by task, with uncertainty across independent tasks. Do not infer general effectiveness from these few exercises.

[The benchmark plan](../PLAN.md) describes six intended conditions. Forecast their size without calling the SDK from `researcher/benchmarks/sdk-runner`.

```sh
npm run effectiveness:dry-run -- --models gpt-5.5 --reps 1 --max-runs 42 --max-budget-usd 8
```

## Add a task

Create `tasks/<id>-<slug>/` with a metadata record following an existing example, a brief README explaining the decision and limitations, a self-contained `task.md`, flat seed files in `starting/` and executable `verify.sh`. The shared [grader](verify.py) handles a single-line answer or a JSON object keyed by item with string, null or unordered string-list fields. Add a correct response, a plausible wrong response and a mutation test. Recheck the generated inventory and dry-run caps.
