# Contributing to Agent Skills for Context Engineering

Start with a task an agent got wrong. A useful report includes the request, the relevant part of the trace, the result and the observation that exposed the mistake. Remove credentials, private records and identifying details. A small synthetic example is often enough.

## Preserve the engineering decision

Read the previous version, its references and any helper the example relies on. Find the observation that changes the action. Before drafting, try the task without the skill and record where the worker had to guess.

For example, an earlier handoff showed `attempt: w3`. The coordinator compares an integer attempt, so a valid reply looked stale. A worker could guess the missing number from a second example and still pass a question about retries. The repair was to give the worker a complete handoff and pass it through the real helper. The [regression test](researcher/scripts/tests/test_skill_examples.py) now delivers a late response, checks that it is ignored and accepts the current attempt.

| If you remove or move this material | Check what the agent can still do |
| --- | --- |
| A constraint or stop condition | Make the right decision with just the installed entrypoint. A required check belongs beside the operation it governs. |
| An algorithm, schema or vendor detail | Find the relevant reference from the decision that needs it. Check units, inputs and outputs against the implementation. |
| An old example | Reproduce its failure on the replacement and show which result changes when one fact changes. |
| An empirical claim | Locate the original source, task, comparison and limitation. Keep a dated result within its measured scope. |

The [retention review](researcher/benchmarks/effectiveness/retention/README.md) lists a decision worth preserving for each skill. Add a regression case when a new failure changes the procedure.

## Write instructions the agent can execute

1. **Choose the boundary.** Use a stable lowercase folder name with hyphens and the same YAML `name`. Write the task and its distinguishing condition in `description`. Test the nearest competing request.
2. **Start the work.** The agent has already selected the skill. Give it the first observation to inspect, the possible actions and the evidence that permits each. Put permission, rollback or retry constraints beside the action. Name what the host must enforce.
3. **Show the result.** Work a case through to a decision, artifact or measurable outcome. Include a changed input and a case where existing work should survive. Let the agent choose the method where different methods satisfy the same checks.
4. **Make detail accessible.** Link conditional methods in `references/` and deterministic helpers in `scripts/` where the agent needs them. State what the caller supplies, what execution changes and how to verify the result. Test the complete folder away from the checkout.

The [template](template/SKILL.md) demonstrates a release handoff. Pick headings that suit your task. The local limit is 500 lines per entrypoint. There is no target length.

## Verify the change

Use the same inputs, tool permissions and budget for the old and new procedures. Ask a fresh worker to solve the task from the installed files. Record what it read, which actions it attempted, the final state and any unnecessary work. Preserve disagreement and failed attempts. Have another reviewer inspect changes to the grading rule.

| Change | Required evidence |
| --- | --- |
| Description or skill boundary | Add the request, competing route and reason to [activation cases](researcher/fixtures/activation-cases.jsonl). Compare the same prompts and seed on both catalogs using the [routing protocol](researcher/benchmarks/router/README.md). Include a [request needing no skill](researcher/benchmarks/router/open-set.jsonl) where appropriate. |
| Procedure, reference or script | Check one real output, one failure and an unaffected case. Record the exact revision. Use [matched trials](researcher/benchmarks/PLAN.md) to estimate a performance change. |
| New skill | Update both [reader](README.md) and [agent](SKILL.md) maps, the [marketplace paths](.claude-plugin/marketplace.json) and [corpus index](researcher/corpus/index.json). Extend router fixtures without changing historical prefixes and check the retry-aware cost forecast. |
| New research or volatile claim | Record the original passage, what would change in the skill, how to disprove the proposed benefit and the limits of the evidence. Follow the [research workflow](researcher/README.md). |

## Run the checks

From a development environment with [the dependencies](requirements-dev.txt) installed, regenerate schema evidence before the inventory. From the repository root run the checks below. The [CI workflow](.github/workflows/validate.yml) also tests the example projects, TypeScript contracts and offline execution plans.

```sh
python3 researcher/scripts/validate_schemas.py --write
python3 researcher/scripts/build_inventory.py --write
python3 -m unittest discover -s researcher/scripts/tests
python3 -m unittest discover -s skills/context-compression/tests
python3 -m unittest discover -s skills/multi-agent-patterns/tests
python3 researcher/scripts/validate_platform_compat.py --require-reference-validator
python3 researcher/scripts/validate_repo.py --strict
python3 researcher/scripts/skill_health.py --strict --no-history
python3 researcher/scripts/check_activation_cases.py
python3 researcher/scripts/check_activation_cases.py --cases researcher/benchmarks/router/prompts.jsonl
python3 researcher/scripts/check_activation_cases.py --open-set --cases researcher/benchmarks/router/open-set.jsonl
python3 researcher/scripts/run_benchmarks.py
python3 researcher/scripts/package_skills.py
```

## Submit evidence for review

Give the reviewer the original failure, what the patch preserves, the expected difference, the results and the remaining uncertainty. Include the migration and rollback path for changed interfaces. A packaging check can find a missing script. It cannot show that an agent uses it correctly.

Use the [runbook](researcher/runbooks/pr-readiness.md) for research proposals. Keep runtime queues, private runs, logs and receipts local. Put public regression fixtures in the test tree. Record benchmark and volatile claims in the [claim index](researcher/claims/index.jsonl) with the owning skill, section, source, strength and review date.

Leave unreviewed techniques in the run's proposal file. After a human decision and an authorized source commit, follow [mechanism promotion](researcher/mechanisms/README.md). The command verifies the committed source and appends the decision to its ledger. Map accepted IDs to the owning skill and regenerate evidence. Passing checks never authorizes a push or merge.

Open an issue for unresolved questions. Critique the evidence and implementation respectfully.
