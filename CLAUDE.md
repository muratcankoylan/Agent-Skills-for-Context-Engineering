# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Use the [decision map](SKILL.md) to find the relevant procedure and the [generated live inventory](researcher/generated/corpus-summary.md) for current versions and counts. Read [the authoring and evaluation study](docs/skill-design-and-evaluation.md) before changing the measurement protocol.

Context engineering is the discipline of curating everything that enters a model's context window (system prompts, tool definitions, retrieved documents, message history, tool outputs) to maximize signal within limited attention budget.

## Repository Structure

- `skills/` - published skill directories, each containing a `SKILL.md` with YAML frontmatter (`name`, `description`) and optional `references/` and `scripts/` subdirectories
- `examples/` - complete demonstration projects; the generated inventory is the count authority
- `docs/` - Research materials and reference documentation
- `researcher/` - File-based research-to-skill operating system: rubrics, mechanism registry, claim provenance, corpus index, run state machine, adversarial benchmarks, continuous loop, launchd service definitions
- `template/SKILL.md` - Worked example of a compact skill
- `SKILL.md` (root) - Collection-level metadata and skill map
- `.claude-plugin/marketplace.json` - Claude Code marketplace with explicit skill paths and a single plugin named by `.claude-plugin/plugin.json`
- `.plugin/plugin.json` - Open Plugins manifest with directory discovery

## Build & Test Commands

No top-level build system. Repo-level gates and per-project tooling below.

### Top-level deterministic gates (run on every PR via CI)

```
python3 -m pip install -r requirements-dev.txt
python3 -m unittest discover -s researcher/scripts/tests
python3 -m unittest discover -s skills/context-compression/tests
python3 researcher/scripts/validate_governance.py --check # authority model and generated view
python3 researcher/scripts/build_inventory.py --check    # corpus references and generated inventory
python3 researcher/scripts/validate_platform_compat.py --require-reference-validator # Agent Skills reference validator + Cursor/Claude/Codex install-layout simulation
python3 researcher/scripts/validate_repo.py --strict       # corpus structure, manifests, rubric math, mechanism registry, claims, corpus index, activation cases, benchmark scenarios, run artifacts
python3 researcher/scripts/skill_health.py --strict --no-history  # package and resource checks
python3 researcher/scripts/run_benchmarks.py               # adversarial benchmark harness + repo + activation gates
python3 researcher/scripts/check_activation_cases.py       # validate routing labels and catalog coverage
python3 researcher/scripts/check_activation_cases.py --open-set --cases researcher/benchmarks/router/open-set.jsonl
python3 replay.py                                         # inspect an interrupted work graph locally
python3 researcher/scripts/package_skills.py              # verify the extracted plugin
```

### Per-run readiness (active runs only)

```
python3 researcher/scripts/validate_run.py --run-dir researcher/runs/<run-id>
```

### Continuous loop (manual or launchd)

```
python3 researcher/scripts/loop_discover.py
python3 researcher/scripts/loop_step.py --allow-fetch
python3 researcher/scripts/loop_daily.py
python3 researcher/scripts/loop_status.py

researcher/orchestration/launchd/install.sh    # macOS daemon
researcher/orchestration/launchd/uninstall.sh
```

### Example projects

#### examples/llm-as-judge-skills (TypeScript, Node >= 18)
```
cd examples/llm-as-judge-skills
npm install
npm run build        # tsc
npm test             # vitest (19 tests)
npm run lint         # eslint
npm run format       # prettier
npm run typecheck    # tsc --noEmit
```

#### examples/interleaved-thinking (Python >= 3.10)
```
cd examples/interleaved-thinking
pip install -e ".[dev]"
pytest               # pytest + pytest-asyncio
ruff check .         # linting (100 char line length)
```

#### examples/digital-brain-skill (Node.js)
```
cd examples/digital-brain-skill
npm run setup
npm run weekly-review
npm run content-ideas
npm run stale-contacts
```

## Skill Authoring Rules

Use [CONTRIBUTING.md](CONTRIBUTING.md) and the [template](template/SKILL.md) for the current conventions. Keep the decision, evidence, permission boundary, recovery and expected output in the entrypoint. Link every bundled resource. Cover near misses in activation fixtures. Count a successful package check separately from a successful task.

## Researcher OS Rules

When working through the researcher operating system:

1. **Initialize runs via `research_loop.py init`**: it creates `run-state.json`, queue entry, thread log, source evaluation scaffold, and mechanism proposal template
2. **Advance state explicitly**: use `retrieve`, `evaluate`, `propose`, `novelty`, `validate-run`, `pr-ready`, `close` subcommands; do not edit `run-state.json` by hand
3. Follow the human review and durable source requirements in [CONTRIBUTING.md](CONTRIBUTING.md) before any mechanism promotion.
4. **Add claim provenance** to `researcher/claims/index.jsonl` for any numeric, benchmark, or volatile claim added to a skill
5. **Never invoke paid LLMs from the continuous loop**: HTTP retrieval is stdlib-only, judge adapters are explicitly out of scope until budget-gated
6. **Never commit runtime queue/report files**: `.gitignore` covers `researcher/queue/*.jsonl`, `researcher/reports/{logs,snapshots,loop-events.jsonl,loop-failures.jsonl,status.md,parked-review.md}`, and `researcher/runs/*/` except the seed run

## Plugin Architecture

All published skills are distributed as a single plugin (`context-engineering`) in the marketplace manifest. This avoids cache duplication: Claude Code caches each plugin's `source` directory separately, so multiple plugins pointing to `source: "./"` would each cache a full copy of the repo.

Hosts differ in what they show before activation. Test local discovery and explicit invocation separately.

## Key Design Principles

- **Context quality over quantity**: attention scarcity and lost-in-middle behavior mean more context is not always better
- **Sub-agents isolate context**: they exist to manage attention budget, not simulate org roles
- A published skill must work by itself. Link a resource where a decision needs it. Mention another skill only if the next step consumes a specific result.
- Run example scripts against synthetic inputs and check their actual effects.
- **Deterministic first, model-judged second**: structure, schema, rubric math, manifest sync, retrieval status, and registry shape must pass before any LLM judge is invoked
- Require explicit approval for each branch, commit, PR, push and merge action.
