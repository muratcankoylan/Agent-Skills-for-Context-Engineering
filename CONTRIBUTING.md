# Contributing to Agent Skills for Context Engineering

Start with a failure. A useful change lets an agent make a decision it previously missed. For a report, give the request, the observed outcome and the check that exposed the problem. Remove private records before sharing a trace.

## Write for the agent doing the work

Read the [small worked example](template/SKILL.md). Its headings fit that task. Choose your own.

1. **Write the selection cue once.** Use a stable lowercase name with hyphens and a quoted YAML description. State the task and the detail that distinguishes it from its nearest neighbor. A caller choosing between shortening a transcript and recovering an interrupted payment needs to see that difference before loading either file.
2. **Start at the decision.** An agent that opened the file needs its next observation or action. Remove introductory promises, synonyms for the title and directions about selecting the skill. Put a failure condition beside the operation it changes. State what the runtime must enforce.
3. **Show the consequence.** Work one case far enough to produce an artifact or verdict. Change a consequential fact. If the action stays the same, explain why or choose a better example. Preserve room for alternative procedures that meet the same requirements.
4. **Keep the skill portable.** Put conditional methods in `references/` and deterministic operations in `scripts/`. Link each bundled resource where it is useful. Describe inputs, effects and the result a caller can check. Test in a copy with no neighboring skills. Keep the entrypoint under the local 500-line ceiling.
5. **Cut by deletion.** Remove each generic warning or summary in turn. Keep text whose absence changes a decision, prevents a demonstrated error or makes a necessary resource discoverable. Keep review notes and study metadata outside the entrypoint.

## Integrate a revision

Keep the name aligned with its directory. For additions, update the decision maps in [README.md](README.md) and [SKILL.md](SKILL.md), explicit paths in `.claude-plugin/marketplace.json` and the [corpus index](researcher/corpus/index.json). Verify the Claude and Open Plugins manifests agree. Keep the release version synchronized with both manifests, marketplace metadata and the root map.

Add a request, its nearest competing route and a reason to [activation cases](researcher/fixtures/activation-cases.jsonl). Add router prompts and check the retry-aware CI forecast. For a description edit, compare the same tasks and seed on both catalogs using the [routing protocol](researcher/benchmarks/router/README.md). For a body change, verify a concrete outcome. Publish failures and diagnostics too. Include a nearby ordinary request in the [mixed packet](researcher/benchmarks/router/open-set.jsonl) when a new skill risks unnecessary activation. Preserve historical fixture prefixes so recorded comparisons remain replayable.

From a development environment with `requirements-dev.txt` installed, regenerate evidence and run the relevant checks. The [CI workflow](.github/workflows/validate.yml) includes the complete list.

```sh
python3 researcher/scripts/validate_schemas.py --write
python3 researcher/scripts/build_inventory.py --write
python3 -m unittest discover -s researcher/scripts/tests
python3 researcher/scripts/validate_platform_compat.py --require-reference-validator
python3 researcher/scripts/validate_repo.py --strict
python3 researcher/scripts/skill_health.py --strict --no-history
python3 researcher/scripts/check_activation_cases.py
python3 researcher/scripts/check_activation_cases.py --open-set --cases researcher/benchmarks/router/open-set.jsonl
python3 researcher/scripts/run_benchmarks.py
python3 researcher/scripts/package_skills.py
```

## Researcher Operating System Contributions

The repository ships with a file-based research-to-skill operating system in `researcher/`. Contributions that introduce skill changes derived from external research should flow through it.

### Run lifecycle

```
initialized -> retrieved -> evaluated -> proposed -> novelty_checked -> validated -> pr_ready -> closed
```

Use `researcher/scripts/research_loop.py` subcommands rather than editing `run-state.json` by hand. Each transition appends to the run's thread log and updates the state machine atomically.

### Mechanism promotion

New behavior changes proposed for the corpus go through `researcher/mechanisms/registry.jsonl`. The promotion path is gated:

1. Author the proposal in the run's `proposals/mechanism-proposal.jsonl`.
2. Pass `validate_run.py --run-dir <run>`.
3. Keep pending proposals local. Leave the skill's `mechanism_ids` empty if it has no accepted mechanism. A passing validator does not authorize promotion.
4. After human approval and a commit containing the skill, record the reviewer, `event_type`, `source_commit` and a committed `source_path` in the accepted event. The current promotion helper writes a run-directory reference alone. Follow the durable event procedure in [AGENTS.md](AGENTS.md) until the helper emits a complete event. Reconcile the registry, ledger, corpus map and generated evidence together.

Rejected mechanisms append to `ledgers/rejected.jsonl` so future agents do not rediscover them.

### Claim provenance

Any numeric, benchmark, or volatile claim added to a published skill should also receive an entry in `researcher/claims/index.jsonl` with `claim_id`, `owning_skill`, `section`, `source_url`, `retrieved_at`, `evidence_strength`, `volatility`, and `last_reviewed`. The validator checks ownership and source paths.

### Parked runs

Runs that hit human-review gates land in `researcher/queue/parked.jsonl` and the dashboard at `researcher/reports/parked-review.md`. Reviewers should:

1. Read `researcher/runs/<run-id>/THREAD.md` and `sources/evidence/`.
2. Complete the next required step (retrieve, evaluate, propose, novelty, validate-run, or pr-ready).
3. Close the run with `research_loop.py close --status accepted|rejected|reference-only|abandoned --reason <text> --reviewed-by <handle>`.

The continuous loop will reap closed runs into `researcher/queue/done.jsonl` on the next iteration.

### Runtime state is not committed

`researcher/runs/*/` (except the seed run), `researcher/queue/*.jsonl`, and `researcher/reports/{logs,snapshots,loop-events.jsonl,loop-failures.jsonl,status.md,parked-review.md}` are gitignored. PRs should not introduce new committed runs; bug fixtures belong in `researcher/fixtures/` instead.

## Review a change

Run one attempt without the skill before drafting the fix. Keep the original inputs and expected outcome. Ask a fresh agent to attempt the same task using the skill and inspect what it read and did. Include one changed fact that should reverse the decision and one neighboring request that should bypass this skill. Where outcomes are equivalent, prefer the simpler instruction. Record regressions. Separate exploratory trials from [controlled effectiveness studies](researcher/benchmarks/PLAN.md).

Review the causal chain from source passage to proposed behavior to observed output. A research paper can justify an experiment. A change in word count, keyword overlap or formatting cannot demonstrate better decisions. Require independent review if the same change also modifies its grader.

## Code of Conduct

This project follows a professional, technical collaboration model. Be respectful of different perspectives and focus on improving the collective knowledge base.

## Questions

For questions about contributing, please open an issue for discussion.

