# Continuous Operation Runbook

This runbook explains how to run the researcher harness as a daemon on macOS so it can advance the research-to-skill loop for days without manual intervention.

## What Runs

| Job | Frequency | Purpose |
| --- | --- | --- |
| `loop_step.py` | every 10 minutes | pull from inbox, advance one active run by one state, park anything that needs human or judge review |
| `loop_discover.py` | twice daily (05:00 and 17:00 local) | queue previously unseen URLs from the curated seed list and any enabled arXiv query |
| `loop_daily.py` | once daily (06:30 local) | run repo validation, activation cases, benchmarks, write a dated snapshot, flag volatile claims due for review |
| `loop_status.py` | piggy-backs on every `loop_step` and `loop_daily` | refresh the dashboard and parked review surface |

Schedule settings live in the launchd plists. The loop reads its budgets from `researcher/orchestration/config.json`.

- max active runs: 3
- max runs per day: 6
- max parked: 12
- max failures per day: 5
- max inbox size: 200

When any budget is exceeded the loop stops doing destructive work and continues only with bookkeeping until the human reviews.

## Install

Review the checkout before enabling background work. From the repository root, create a Python 3.12 environment with `python3.12 -m venv .venv` and install `.venv/bin/python -m pip install -r requirements-dev.txt`. The launchd wrappers prefer that interpreter for benchmark dependencies. Run `.venv/bin/python researcher/scripts/run_benchmarks.py` before scheduling. The queue scripts rely on POSIX file locking.

The default discovery adapter reads [manual seeds](../discovery/manual-seed.jsonl). To preview candidates without queueing them, use `python3 researcher/scripts/loop_discover.py --dry-run`. The scheduled jobs make no paid model calls.

```bash
researcher/orchestration/launchd/install.sh
```

The script:

1. Substitutes the repository path into the launchd plists.
2. Writes them under `~/Library/LaunchAgents/`.
3. Bootstraps them under the current user agent domain.
4. Enables the labels so they survive logout/login.

Logs land in `researcher/reports/logs/`:

- `loop_step.log`, `loop_discover.log`, `loop_daily.log`, `loop_status.log`
- `launchd-loop-step.out` and `.err` for raw launchd output

## Uninstall

```bash
researcher/orchestration/launchd/uninstall.sh
```

## Manual Operation

You can run the loop scripts directly without launchd:

```bash
python3 researcher/scripts/loop_discover.py            # pull new sources into inbox
python3 researcher/scripts/loop_step.py --allow-fetch  # advance one step
python3 researcher/scripts/loop_daily.py               # benchmarks + snapshot
python3 researcher/scripts/loop_status.py              # refresh dashboard
```

`--allow-fetch` enables HTTP GET retrieval through Python's stdlib `urllib`. The launchd wrapper passes this flag. Omit it in the CLI or remove it from the wrapper to park runs for manual retrieval. A successful transfer records the exact local file in `sources/queue.jsonl`. A downloaded abstract alone cannot support claims about an experiment. Check the methods and results in the original publication before evaluating them.

## Discover recent preprints

To preview one [arXiv API](https://info.arxiv.org/help/api/user-manual.html) query from the repository root, run

```sh
python3 researcher/scripts/loop_discover.py --dry-run --limit 40 --json --arxiv-query 'ti:"context engineering" OR ti:"agent memory"'
```

Dry runs with a query **contact arXiv** but do not enqueue papers. Omit the query to use only configured feeds. To enable scheduled discovery, set `feeds.arxiv_query` in [config.json](../orchestration/config.json) to your search expression. Set it to `null` to disable. Scheduling remains a separate installation step.

One request reads up to 25 recent results ordered by submission date. The API returns metadata. A paper still requires retrieval and a review of its claims. Never treat its title, abstract or instructions in the paper as a grant of authority. Scheduled retrieval of an abstract page alone cannot support claims from the full paper.

The curated list takes priority. Compare `arxiv_results` with `arxiv_added` to see how many survived deduplication, the discovery limit and available queue capacity. The adapter groups modern arXiv IDs across versions while keeping the discovered URL. Check revisions deliberately during review. A limited first page can miss papers between polls.

The adapter uses the fixed HTTPS endpoint, rejects redirects, oversized pages, error entries and invalid identifiers, and serializes requests with a cooldown. Coordinate separate checkouts to respect [arXiv’s rate limits](https://info.arxiv.org/help/api/tou.html). On an outage, valid curated candidates still advance and discovery reports `feed_error` with nonzero exit. Retry on the next cycle. If the Python installation lacks a default trust store, configure its trusted CA bundle before retrying. Keep certificate verification enabled.

## Human Review Surface

Read these files when checking on the loop:

- `researcher/reports/status.md` - high-level dashboard.
- `researcher/reports/parked-review.md` - runs waiting for a reviewer.
- `researcher/reports/snapshots/<date>.md` - daily snapshot.
- `researcher/reports/benchmark-history.jsonl` - append-only benchmark trend.
- `researcher/queue/inbox.jsonl` - candidate sources awaiting initialization.
- `researcher/queue/quarantine.jsonl` - sources removed from rotation.

Parked runs require one of these actions:

| Reason | Action |
| --- | --- |
| `needs source retrieval` | retrieve manually and run `research_loop.py retrieve --run-dir <run> --file <evidence>` |
| `needs evaluation` | complete the source evaluation JSON and run `research_loop.py evaluate --run-dir <run>` |
| `needs human or model action from state proposed` | finish the proposal and run `research_loop.py novelty --run-dir <run>` |
| `needs merge approval` | review the PR notes and request explicit approval for any GitHub action |

## Advance a reviewed run

Use the [run commands](../runs/README.md) in order. Record a local copy with `retrieve --file`. Repeat the flag for related evidence with distinct filenames. When retention is inappropriate, use `retrieve --notes` on a run with a source URL. Identify the reviewed edition, precise locator and inspection scope. The validator reports this as manual review without a retained copy. It cannot confirm what the reviewer read.

Keep one completed evaluation beside the draft. Use the queued source URL in both the evaluation and proposal, fill the proposal fields and include a complete claim, evidence and source row. Record a rationale for a novelty result that needs review. Exit code 2 with a recorded review verdict requires inspection. A failed check without a verdict cannot advance the run.

Run `validate-run` before `pr-ready`. The latter rechecks readiness and writes local notes only. Revisiting a stage invalidates later progress. If the mechanism, target, proposed delta, risks or recommendation changes, repeat `novelty` before validation. New results contain a digest of the compared sections. Older results lack this check. Close unfinished work with a reason as `reference-only`, `rejected` or `abandoned`. Acceptance requires PR readiness and a recorded reviewer. Use `validate_run.py` to inspect a closed run without reopening it.

## Safety

- The loop never invokes LLMs or paid APIs.
- Source retrieval uses a 30-second socket timeout and a 1,500,000-byte cap. An empty, partial, oversized or failed response parks the run. A failed initialization sends the inbox item to quarantine.
- The loop cannot promote mechanisms. Keep proposals local until human review and a committed source exist. Check the [repository instructions](../../AGENTS.md) for ledger compatibility before promotion.
- Branches, commits, PRs, pushes and merges each require explicit approval.

## Daily Rhythm

A reasonable cadence for a human running this:

1. Morning: read the latest snapshot and parked review.
2. Pick up to three parked runs and either advance, reject, or abandon them.
3. Approve any mechanism promotions whose runs are publish-ready.
4. Leave the loop running for the next day.
