# Benchmark runner

The TypeScript router executes a forced-choice ranking experiment via the Cursor SDK. The effectiveness command only forecasts a plan. `npm run effectiveness:run` exits with an error without calling the SDK. Use the [offline graders](../effectiveness/README.md) for captured outcomes and the [protocol](../PLAN.md) for interpreting them.

## Offline checks

From the repository root with an up-to-date Node 22 installation, run the following. No API key is needed.

```sh
cd researcher/benchmarks/sdk-runner
npm ci --ignore-scripts
npm run typecheck
npm test
npm run router:dry-run -- --models gpt-5.5 --reps 1 --max-runs 150 --max-budget-usd 2
npm run effectiveness:dry-run -- --models gpt-5.5 --reps 1 --max-runs 42 --max-budget-usd 8
```

A forecast is an estimate. The dollar cap checks the cost model before the run. It cannot enforce the provider's final invoice. The router also checks the worst-case attempt count, including a possible format retry. The Stage 3 planner counts one attempt per planned trial.

## Live routing

Use only an authorized budget and Privacy Mode. Keep `CURSOR_API_KEY` in a private environment variable. Run on an isolated checkout containing only material cleared for the trial. The router supplies that key to each SDK call with `settingSources: []` and a fresh, empty working directory per attempt. The settings flag does not restrict file access. Keep sensitive files out of the environment. Never use personal or team settings for an ablation.

Review a dry plan before replacing `router:dry-run` with `router:run`. Set `--models` (comma separated), `--reps`, `--seed`, `--max-runs`, `--max-budget-usd` and `--concurrency`. Use `--fixture` for an alternate router JSONL or effectiveness task directory. Live calls require a positive invocation or forecast cap. Concurrency defaults to one. Progress is logged per completed item.

Run a single writer per sweep. Results live under `../router/results/<UTC-date>-<seed>-<sweep digest>/`. The digest binds the prompt set, fixture, descriptions, template, plan, revision, seed and scoring protocol. Resume rechecks identity and regrades finished rows from the saved response. Exhausted format failures stay in the sample. Other failed items may be retried on resume, so record interrupted runs and costs separately. Off-plan files stop the run. Use `--no-resume` to create a fresh directory without overwriting earlier results. The invocation cap applies to one invocation of the runner, not to accumulated spend across restarts.

Retain the result directory, summary, runner version and exact inputs privately. `../../reports/router-history.jsonl` is local history. Review the rendered report and its coverage before any public projection.

```sh
python3 ../../scripts/render_router_report.py --results "$results_dir" \
  --fixture ../router/prompts.jsonl --output "$report_path"
```

The renderer requires complete sweep-tagged captures and a matching fixture. Historical untagged runs remain available as dated snapshots. Compare only matched runs. Model availability, serving revisions and sampled outputs can change even with identical seeds.
