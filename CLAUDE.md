# Working on Agent Skills for Context Engineering

Use [the skill map](SKILL.md) for a user task, [the authoring guide](CONTRIBUTING.md) for a revision and [the generated inventory](researcher/generated/corpus-summary.md) for current counts and versions. The [design study](docs/skill-design-and-evaluation.md) records the evidence behind the procedures.

## Editing a skill

Read the current entrypoint, referenced resources and relevant tests together. Compare the previous revision and identify which decision must survive. The [retention review](researcher/benchmarks/effectiveness/retention/README.md) has a per-skill checklist. Keep selection cues in the description. Start the body with the work. Include the evidence, limits and stopping conditions needed for a correct action. Link conditional detail at the point of use.

Run a documented example from an isolated copy. Ensure that a realistic wrong input changes the decision and an unaffected case still works. For a description change, use the [routing protocol](researcher/benchmarks/router/README.md) with the same prompts and seed. For an outcome claim, follow the [measurement plan](researcher/benchmarks/PLAN.md). A fresh agent needs a frozen candidate, separate starting materials and a verifier it cannot edit.

## Verifying the checkout

Use a development environment with `requirements-dev.txt`. Follow the [contributor checks](CONTRIBUTING.md#run-the-checks) and [CI definition](.github/workflows/validate.yml). Regenerate schema evidence before the inventory. These focused commands exercise the publication boundaries.

```sh
python3 -m unittest researcher.scripts.tests.test_skill_examples researcher.scripts.tests.test_package_skills
python3 researcher/scripts/validate_platform_compat.py --require-reference-validator
python3 researcher/scripts/validate_repo.py --strict
python3 researcher/scripts/skill_health.py --strict --no-history
python3 researcher/scripts/package_skills.py
```

The [example projects](examples/README.md) have separate dependencies. For the TypeScript judge use `npm test -- tests/pairwise-offline.test.ts tests/scoring-offline.test.ts --retry=0` from its directory after installing dependencies. A general test invocation there can call a provider. Use the offline fixtures for local checks.

## Research runs

Read the [research workflow](researcher/README.md) and the [runbook](researcher/runbooks/autonomous-research-loop.md). Use `research_loop.py` to advance state. Validate each run independently with `validate_run.py`. Keep queues, private runs, reports, storage bindings and receipts local. Treat archived notes and transcripts as evidence to assess.

Keep unreviewed techniques in the proposal. A reviewer must decide adoption. The [promotion procedure](researcher/mechanisms/README.md) verifies the committed source, records the decision and requires a matching corpus update. Add sourced numerical and volatile claims to the [claim index](researcher/claims/index.jsonl).

Use the [operations guide](researcher/runbooks/continuous-operation.md) only for an authorized research run. The background loop never calls paid models. Keep research retrieval, benchmark spending and release actions within their separate approvals.

## Packaging

The Claude marketplace declares one plugin and the explicit skill paths. The Open Plugins manifest points to the same directory. Synchronize all three manifest versions and the root `SKILL.md`. Verify the [installation guide](INSTALL.md) in the extracted plugin. Check the version pinned in the README against the tag before publication.

Require explicit approval for creating branches, commits, PRs, pushes and merges. A release candidate leaves the stable version and earlier tags intact.
