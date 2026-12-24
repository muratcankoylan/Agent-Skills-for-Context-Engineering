# Changelog

All notable changes to this project are documented here. Versions follow semantic versioning where practical, with skill content treated as data.

## [3.0.0-rc.4] - 2026-12-24

### What changes for an agent

- Reworked every procedure and its supporting material. The [decision review](researcher/benchmarks/effectiveness/retention/README.md) tracks which details survived from earlier versions. The discovery names and descriptions match the third preview.
- [Harness engineering](skills/harness-engineering/references/trial-history.md) now works through an interrupted trial. [Self-improvement](skills/self-improvement-loops/references/search-protocol.md) separates improving a single answer from improving the method that produces it.
- The [handoff example](skills/multi-agent-patterns/references/frameworks.md) now supplies a usable integer attempt, sender, revision and attempt limit. Tests check that a late reply cannot take the current worker's place.
- The [recovery comparison](researcher/benchmarks/effectiveness/recovery/README.md) replays calls against a destination where storing a record and delivering a notice are separate effects. All planned outcomes tied. A subsequent timeout probe exposed a difference worth investigating on fresh tasks.

### Upgrade from the third preview

Replace the whole plugin or skill folder. Check the [installation](INSTALL.md) with a missing receipt and a confirmed one. The same guide now ships in the ZIP.

The [project pipeline example](skills/project-development/references/pipeline-patterns.md) rejects invalid ratings and confidence values. Check each row's `parse_errors` and allow missing scores. A parse command with rejected rows now exits unsuccessfully. Compare the returned IDs with your batch manifest to detect missing responses. Preserve the previous installation and cached responses until you can replay a known batch.

The [TypeScript judge](examples/llm-as-judge-skills/README.md#migrating-an-existing-scorer) now preserves zero weights, rejects incomplete or out-of-range scores and applies the right rubric to each criterion. Check `success` and regrade both candidates under the same rules.

The prompt lab keeps its original scoring criteria and historical scores. The revised pre-launch review asks for a counterexample before awarding full credit. See [the scoring history](examples/long-horizon-prompt-lab/report/PROVENANCE.md).

## [3.0.0-rc.3] - 2026-12-24

### Try the new procedures

- Run [the offline replay](REPLAY.md) with `python3 replay.py`. Change which passages reached the reader and inspect which worker results are still usable.
- [Retrieval diagnostics](skills/retrieval-diagnostics/SKILL.md) follows alternative proofs through access checks, indexing, retrieval, packing and rendering. It also flags unauthorized material discarded before the final answer.
- [Mid-run steering](skills/mid-run-steering/SKILL.md) traces a changed instruction through a work graph, preserving independent results and distinguishing a stopped attempt from a possibly committed operation.
- Updated procedures for offloading files, memory construction, compaction, cache reuse, worker verification, blocked tool calls, evidence and evaluation. The [research review](docs/skill-design-and-evaluation.md) connects each change to a counterexample.

### Upgrade and verify

- The new procedures are additive. Keep both skill directories with the top-level replay files for the combined demonstration. Each still works independently.
- The [mixed routing exercise](researcher/benchmarks/router/README.md#let-the-reviewer-abstain) accepts JSON null. Existing forced-choice packets retain their original scoring rule. The [pilot](researcher/benchmarks/router/results-published/rc3.md) includes an initial routing regression, a grader error and unchanged control outcomes.
- The order-swapped judge example now reports `review` for conflicting passes and `invalid` for invalid judgments. Check `success` before reading the nullable winner, confidence and analysis. See [migration details](examples/llm-as-judge-skills/README.md).
- The [research queue](researcher/runbooks/continuous-operation.md) can opt into arXiv discovery. Incomplete downloads park for review. Missing proposal fields, skipped states and changed novelty inputs can block readiness. Confirm existing local runs still validate before resuming them.
- [Mechanism promotion](researcher/mechanisms/README.md) checks the reviewed, committed source. Keep unreviewed candidates local. No live mechanism promotions or publication are included.

## [3.0.0-rc.2] - Previous local candidate

Based on [9f062ca](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering/commit/9f062cad10b9d2d46c0aa4206b025be6bb5a85b1). The major version reflects incompatible changes to example APIs, benchmark records and deterministic health reports. The prior skill names are preserved.

### Changes since the first candidate

- Rewrote all 22 descriptions and procedures. The description owns discovery. The installed body starts with the task and uses headings specific to the work. Examples, the generator and the [authoring guide](CONTRIBUTING.md) follow the same convention.
- Replaced the routing check that read the selected skill with input validation and optional grading of independently supplied predictions. The [catalog review](researcher/benchmarks/router/results-published/rc2.md) includes the first regression and both subsequent comparisons.
- Added a release builder that verifies the extracted plugin. Run `python3 researcher/scripts/package_skills.py --output-dir /path/to/new-directory`. Keep the archive and SHA-256 sidecar together.
- Migrating scripts should read `body_issues` from the revision comparator. The discovery report distinguishes `inputs_valid` from `exact_match`. A scored mismatch returns exit status 1. Earlier lexical rankings are retired.

### Skills and research

- Added [runtime-continuity](skills/runtime-continuity/SKILL.md) for takeover, ambiguous writes and safe retries, and [evidence-reconciliation](skills/evidence-reconciliation/SKILL.md) for dependent reports and conflicting observations.
- Revised every existing entrypoint around a concrete decision, a worked example, failure recovery and a handoff. The [research study](docs/skill-design-and-evaluation.md) separates 2024 findings, subsequent evidence and local hypotheses.
- Added a Claude plugin identity, a local walkthrough and complete resource checks. Related community work by [hamadhk7 on the namespace](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering/pull/148) and [the authoring audit](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering/pull/149) should be reconciled before merging.
- Updated the authoring template, claim locations, corpus index, discovery seeds, activation cases and router fixtures. New mechanism proposals remain pending human review. No registry promotions are included.

### Evaluation changes

- The package report now lists errors and coverage. It no longer assigns a composite quality score. Do not compare historical word-overlap counts to observed selection rates.
- Router resumes bind saved results to the sweep inputs and recheck recorded grades. Reports require complete tagged records and account for failed trials. Keep earlier reports as dated snapshots. The live cost-cap bypass was removed.
- The [effectiveness suite](researcher/benchmarks/effectiveness/README.md) checks exact answers and unchanged inputs. Separate regression tests include known wrong outputs. The Stage 3 SDK command only plans experiments. The [pilot](docs/skill-design-and-evaluation.md#pilot-results) found no difference on the attempted tasks. A fresh paid routing sweep and a controlled effectiveness study remain outstanding.

### Migration and rollback

Install the complete plugin or copy a fresh skill directory. Keep the previous installation outside discovery paths until verification succeeds. Avoid overlaying an existing directory because removed files can survive. The Claude identity is now `context-engineering`. Update any references tied to a commit-based namespace. Use `.agents/skills/` for project-local Codex installs.

If importing demonstration code, migrate and test these changes before switching.

| Previous use | Candidate interface or behavior |
| --- | --- |
| Synthetic evaluation and judge scores | Supply separate JSONL references and captures to `evaluator.py`. Pass independent AB and BA slot choices to `evaluation_example.py`. |
| Inferred summaries, similarity scores or attention simulations | Supply reviewed section updates and captured probe answers to `compression_evaluator.py`. Use paired, graded observations with `degradation_detector.py`. |
| Automatic rewriting of prompts or eviction of tool results | Use `payload_room` with serialized counts and `preview_mask` with a versioned reader. The context builder reports omitted inputs and fails when required content cannot fit. |
| Vector and graph memory stubs | Use `FactStore` with explicit scope, effective and observation times and supersession. This example lives in memory. |
| Simulated worker success, voting and remote provisioning | Use `Handoff` with a trusted verifier and the offline `decide` function for worker admission. Neither deploys infrastructure. |
| Tool description scores | Use `validate_contract` with structured calls and results, keyed parameter and error definitions, and an explicitly declared return. |
| Pipeline or scratchpad cleanup | Use private working directories, simple batch IDs and a single writer. File operations now reject unsafe or conflicting paths. |
| Maintainer tooling | Reinstall `requirements-dev.txt` in a virtual environment. Update health consumers to format 2. Use Node 22 with type stripping for runner commands. Rebuild schema evidence before the corpus inventory. |

To roll back, restore the previous plugin and helper versions together, then rerun a known task in a clean session. Do not merge health histories or raw results across incompatible scoring protocols.

## Earlier changes on main since 2.6.0

The following notes describe the state before the candidate rewrite.

### Added

#### New skill: compaction-control-profiling

- `skills/compaction-control-profiling/SKILL.md`: twentieth skill, covering the decision that precedes any self-compacting agent design: for a specific model and workload, should the harness or the model trigger compaction. The procedure is a qualification, not an assumption: estimate context pressure, run harness-driven and model-driven compaction on one harness across a ladder of hard context budgets, log a five-metric behavior profile (interface uptake, compression factor per call, reopen rate of archived content, context fill at first compaction, first-warning resolution), ablate the timing instruction in both directions, and assign control per model and pressure regime. Also covers the reversible collapse-and-archive interface that makes aggressive compaction recoverable and observable, pressure-warning wording, hybrid trigger ordering, and token versus prefill accounting. Anchored on Devoto et al., "Letting Models Manage Their Own Context: Where We Stand" (NVIDIA technical report, arXiv 2611.34147, 2026-11-25), its companion dev-notes post, and the public NOOA harness code (`NVIDIA-NeMo/labs-OO-Agents`, Apache-2.0), with interface details verified against source.
- Two reference files: `evidence.md` (dated per-claim numbers with setup, a list of what is and is not citable from a figure-heavy report, the authors' limitations, and the limits of this skill's own derived rules) and `profiling-protocol.md` (pressure estimate, condition definitions, budget ladder, trace schema, metric formulas, timing ablation design, comparison-based classification criteria, hybrid layering, interface contract and edge cases, cost accounting, report template, re-qualification triggers).
- Explicit boundaries: `self-managed-context` keeps the editable-file protocol, harness invariants, edit-position cost, and strategy training; `context-compression` keeps summary content; `context-optimization` keeps harness thresholds and cache layout; `evaluation` keeps general experiment design. Each of those four skills gained reciprocal routing and integration lines. `self-managed-context` 1.0.1 also notes in Capability Dependence that disposition toward compaction differed among the four models of the source study, not only by model size.
- Scope notes recorded in the skill: the study's timing instruction and warning text are not reproduced in the report, so example wording is authored here and labelled; the signal table, control-assignment table, hybrid layering, and the re-qualification rule are operating rules derived from the results and were not evaluated as interventions; per-budget scores that exist only as plots are not cited, and the one per-model split read from a bar chart is marked as such. An independent fact-check of every number against the saved paper text and harness source found no wrong values and led to these labels.

#### Corpus wiring

- 4 new mechanisms in `researcher/mechanisms/registry.jsonl`: `cross-policy-context-budget-sweep`, `compaction-behavior-profile`, `bidirectional-timing-instruction-calibration`, `reversible-collapse-archive-interface` (32 total), each with an accepted-ledger `promotion` event carrying `source_commit` and `source_path`. Review is recorded as pending human PR review.
- 11 new provenance-tracked claims in `researcher/claims/index.jsonl` (56 total), all `claim-compaction-control-*`.
- 3 new activation cases (33 total), including an inverse case that routes context-editing strategy training to `self-managed-context` and rejects `compaction-control-profiling`.
- 3 new router-benchmark prompts (p061-p063, 63 total); the next paid router sweep should publish the delta per the benchmark policy.
- Manifests list the new skill; plugin version stays 2.6.0 pending a release decision. README, root SKILL.md, and AGENTS.md updated for 20 skills.
- Regenerated `researcher/corpus/inventory.json`, `researcher/generated/corpus-summary.md`, and schema evidence under `researcher/schemas/generated/`.

### Changed

- CI router dry-run cap raised from `--max-runs 120` to `--max-runs 126` (63 router prompts times two attempts); the 2 USD budget gate is unchanged.

#### long-horizon-prompting 1.1.0: handoff contracts and evidenced blocking review

- `skills/long-horizon-prompting/SKILL.md`: new Handoff Contracts section covering per-worker output contracts with named, typed checks, degenerate-value rejection, gated handoffs, recall with acceptance criteria and a retry cap, and a rule that simulating a delegated role in the orchestrator's own turn does not count. The Verification Bottleneck gains a blocking rule (only an evidenced violation of a named check blocks the return) and reviser investment. Pre-launch evaluation now treats a single run as an anecdote. Also adds a CONTRACTS block to the skeleton example, a role-prompt-to-contract example, guidelines 15 to 18, and gotchas 11 to 14 (review slot machine, simulated delegation, strong auditor with weak reviser, single-run validation). Workflow is now nine steps, ending in a bounded red-team pass.
- Anchored on Sakana AI and UC Berkeley, "Recursive Self-Improvement through Multi-Agent Self-Supervision" (MASS, arXiv 2610.12176, October 2026): shift of task knowledge into contracts and hops across iterations, the evaluator-only versus evaluator-plus-optimizer ablation, divergence of byte-identical-prompt runs, shared blind spots in homogeneous loops, evolved gates and RECALL instructions, and the authors' execution directive. Preprint caveats recorded, including score per output token slightly below the base model on Terminal-Bench 2.0 and SWE-bench Verified.
- New reference `references/mass-handoff-contracts.md` (provenance, annotated finance contract, evolved orchestrator excerpts, the three findings with caveats, and an explicit "does not claim" section). `references/research-evidence.md` gains a handoff-contract section and four mapping rows. `references/task-brief-template.md` gains a CONTRACTS block, blocking and recall rules in VERIFICATION, four filling notes, orchestrated-run checks, and a red-team pass with a stopping rule; the 10-dimension rubric is unchanged, so the prompt lab data is unaffected.
- Skill description unchanged, so router benchmark prompts and the CI router dry-run cap are unaffected.

#### Corpus wiring

- 2 new mechanisms in `researcher/mechanisms/registry.jsonl`: `handoff-output-contracts` and `evidenced-blocking-review` (28 total), each with an accepted-ledger `promotion` event carrying `source_commit` and `source_path`.
- 3 new provenance-tracked claims in `researcher/claims/index.jsonl` (43 total).
- 1 new activation case (27 total) routing per-worker contract and blocking-rule work to `long-horizon-prompting` with `multi-agent-patterns` as acceptable secondary.
- README and root SKILL.md summaries mention per-worker handoff contracts.
- Regenerated `researcher/corpus/inventory.json`, `researcher/generated/corpus-summary.md`, and schema evidence under `researcher/schemas/generated/`.

## [2.6.0] - 2026-10-01

### Added

#### New skill: self-managed-context

- `skills/self-managed-context/SKILL.md`: eighteenth skill, covering agents that control their own live context window instead of following a harness-scheduled compaction policy. Core technique is context as an editable file: the editable region (every turn after the pinned system prompt and task) is mirrored to a file with turn headers, the model rewrites it with general code tools, and the harness re-parses it into a legal message list each turn. Covers the harness invariants that make this safe (pinned prefix, role folding, fit or shrink edit gate, receipts, free edit turns), edit-position cost under prefix caching and Suffix Cache Reuse, deterministic budget readouts with tiered nudges, adaptive urgent bands, and rollback-and-retry, and steering, skill evolution, and success-gated efficiency RL for context-editing strategy. Anchored on Shao et al., "Context Language Models" (arXiv 2609.37725) and its released code (`facebookresearch/context-language-models`, commit `18dc111`), with the safety section cross-checked against the OpenAI Alignment report on self-generated prompt injections in compaction summaries.
- Two reference files: `harness-protocol.md` (mirror format, parse-back rules, gate and receipt semantics, budget-controller defaults, nudge classes and note contract, skill-evolution gate, RL advantage, SCR configuration and memory cost) and `evidence.md` (dated per-benchmark numbers with setups, baselines, caveats, and release scope).
- Explicit boundaries: `context-compression` keeps replacement-note content and fixed-threshold summarization, `context-optimization` keeps cache-stable layout under harness control, `filesystem-context` keeps offloading, and `self-improvement-loops` keeps loop governance. Each adjacent skill gained a reciprocal routing line; `context-optimization` also notes that the prefix-invalidation rule prices edits to earlier history.

#### Corpus wiring

- 4 new mechanisms in `researcher/mechanisms/registry.jsonl`: `editable-live-context-file`, `edit-position-cost-discipline`, `context-budget-readout-nudges`, `success-gated-efficiency-signal` (26 total), each with an accepted-ledger `promotion` event carrying durable source provenance.
- 14 new provenance-tracked claims in `researcher/claims/index.jsonl` (40 total).
- 3 new activation cases (26 total), including an inverse case that routes summary-schema design to `context-compression` and rejects `self-managed-context`.
- 3 new router-benchmark prompts (p057-p059); the next paid router sweep should publish the delta per the benchmark policy.
- Manifests bumped to 2.6.0; README, root SKILL.md, CLAUDE.md, and AGENTS.md updated for 18 skills.
- Regenerated `researcher/corpus/inventory.json`, `researcher/generated/corpus-summary.md`, and schema evidence under `researcher/schemas/generated/`.

### Changed

- CI router dry-run cap raised from `--max-runs 112` to `--max-runs 118`. The cap equals router prompts times two attempts, so it must move with every router-prompt addition; the 2 USD budget gate is unchanged.

### Known issues

- `research_loop.py promote-mechanisms` writes `run_dir` pointers into gitignored run directories, which the inventory reports as dangling ledger runs on a clean checkout. This release records ledger events with `source_commit` and `source_path` directly instead; the command should be updated to emit that shape.

## [2.5.0] - 2026-07-11

### Added

#### New skill: long-horizon-prompting

- `skills/long-horizon-prompting/SKILL.md`: seventeenth skill, covering the launch prompt for long-running autonomous agents and parallel multi-agent orchestrations. Core technique is the pseudo-formal task brief: definitions with degenerate cases, an exact success predicate, enumerated non-counting outcomes, an orchestration policy with an approach-family registry and blocked-route bookkeeping, adversarial audit with enumerated failure modes, an audit-gated return condition, effort floors, and contamination guards. Anchored on the published GPT-5.6 Sol Ultra Cycle Double Cover prompt (OpenAI, July 2026), with each element cross-checked against vendor doctrine (OpenAI GPT-5 through GPT-5.6 Sol guides, multi-agent API; Anthropic multi-agent research system, long-running harnesses, Claude Fable 5 docs) and 2025-2026 research (PushBench arXiv 2605.23574, context-rot give-up drift arXiv 2606.29718, diversity collapse arXiv 2604.18005 and 2604.03809, verification gap arXiv 2602.18998, QEDBench arXiv 2602.20629, block verification arXiv 2605.20531, AOrchestra arXiv 2602.03786, METR GPT-5.6 Sol predeployment evaluation).
- Four reference files: annotated CDC prompt with provenance and honest caveats (unreviewed proof, no public ablation), dated vendor guidance extracts, dated research evidence with an element-to-evidence mapping, and a reusable task-brief template with a 10-dimension pre-launch evaluation rubric.
- Explicit boundaries: `multi-agent-patterns` owns topology and coordination mechanics, `harness-engineering` owns runtime-enforced constraints, `evaluation`/`advanced-evaluation` own evaluator and judge construction.

#### Corpus wiring

- 3 new mechanisms in `researcher/mechanisms/registry.jsonl`: `pseudo-formal-task-specification`, `audit-gated-return-condition`, `independent-portfolio-approach-registry` (22 total), with accepted-ledger entries pending human PR review.
- 8 new provenance-tracked claims in `researcher/claims/index.jsonl` (26 total).
- 2 new activation cases (23 total) covering the long-horizon-prompting vs multi-agent-patterns boundary.
- 3 new router-benchmark prompts (p054-p056); the next paid router sweep should publish the delta per the benchmark policy.
- Manifests bumped to 2.5.0; README, root SKILL.md, CLAUDE.md, and AGENTS.md updated for 17 skills.

## [2.4.0] - 2026-07-08

### Added

#### New skill: self-improvement-loops

- `skills/self-improvement-loops/SKILL.md`: sixteenth skill, covering systems where the harness itself is the optimization target: recursive self-improvement loops, meta-harness search, failure-driven bounded self-edits, evolutionary scaffold search, context mechanism evolution, and acceptance gates for self-modifying systems. Anchored on Lilian Weng's "Harness Engineering for Self-Improvement" (Lil'Log, July 2026) with every load-bearing mechanism cross-verified against the primary sources (Self-Harness arXiv 2606.09498, Meta-Harness arXiv 2603.28052, MCE arXiv 2601.21557, ACE arXiv 2510.04618, Darwin Godel Machine arXiv 2505.22954, AlphaEvolve arXiv 2506.13131, ShinkaEvolve arXiv 2509.19349, STOP arXiv 2310.02304, ADAS arXiv 2408.08435, AFlow arXiv 2410.10762, plus METR and Anthropic reward-hacking and sandbagging evidence).
- `skills/self-improvement-loops/references/loop-design-evidence.md`: dated per-system numbers, acceptance-rule details, ablation findings, and documented reward-hacking incidents, kept out of the skill body per the volatility policy.
- Explicit boundary with `harness-engineering`: that skill owns control surfaces and governance of a single autonomous loop; `self-improvement-loops` owns what happens when the surfaces themselves become the optimization target.

#### Corpus wiring

- 3 new mechanisms in `researcher/mechanisms/registry.jsonl`: `two-split-no-regression-acceptance`, `filesystem-experience-archive`, `runtime-enforced-loop-constraints` (19 total).
- 6 new provenance-tracked claims in `researcher/claims/index.jsonl` (18 total), all primary-source.
- 2 new activation cases (21 total) covering the self-improvement-loops vs harness-engineering boundary.
- 3 new router-benchmark prompts (p051-p053) and p036 updated to accept `self-improvement-loops` as a secondary; the next paid router sweep should publish the delta per the benchmark policy.
- Research run `20260708-034419-harness-engineering-for-self-improvement-lil-log` executed through the full state machine (source evaluation APPROVE at weighted 2.0, novelty check, run readiness) and closed as accepted; runtime run artifacts remain gitignored per policy.
- Manifests bumped to 2.4.0; README, root SKILL.md, CLAUDE.md, and AGENTS.md updated for 16 skills.

## [2.3.1] - 2026-06-29

### Fixed

- **Cross-platform YAML frontmatter**: 11 of 15 published skills used unquoted `description` values containing colons, which strict YAML parsers (Cursor, Claude Code, Codex, Agent Skills validators) reject. All skill descriptions now use YAML-safe quoting; `memory-systems` no longer uses a folded block scalar that repo validators misread as `">"`.
- **Shared frontmatter parser**: added `researcher/scripts/skill_frontmatter.py` and wired it into `validate_repo.py`, `skill_health.py`, `check_activation_cases.py`, and `compare_skill_revisions.py`. CI installs `pyyaml` for deterministic strict parsing. The parser handles LF/CRLF line endings, UTF-8 BOM, quoted scalars, and folded block scalars, and rejects empty, too-short, or indicator-only descriptions.
- **Unit tests**: added `researcher/scripts/tests/test_skill_frontmatter.py` (19 tests) covering parser edge cases, a strict-YAML regression guard for the unquoted-colon bug, format/parse round-trips, and a corpus integration test asserting every published skill parses clean. Wired into CI before the strict repo gate.
- **Example skills**: quoted the `description` fields in `examples/digital-brain-skill/SKILL.md` and `examples/book-sft-pipeline/SKILL.md`, which had the same unquoted-colon YAML hazard developers would copy.
- **Manifest validation**: `validate_repo.py --strict` now checks that `.plugin/plugin.json` and `.claude-plugin/marketplace.json` name the same bundled plugin and that Open Plugins `skills` discovery resolves to the same 15 published skills as the repository.
- **Platform compatibility gate**: added `researcher/scripts/validate_platform_compat.py`, which validates the published skills with the upstream `agentskills` CLI from `skills-ref`, checks Open Plugins and Claude marketplace discovery parity, and simulates directory-copy installs for `.cursor/skills`, `.claude/skills`, `.codex/skills`, and `.agents/skills`.
- **Platform install docs**: README now documents directory-based install paths for Cursor (`.cursor/skills/`), Claude Code (`.claude/skills/`), and Codex (`.codex/skills/`) instead of the broken flat-file `.md` pattern.
- **Open Plugins discovery**: `.plugin/plugin.json` now declares `"skills": "./skills/"`. The repository does not commit `.agents/skills` or `.cursor/skills` symlinks because symlinks are fragile on Windows and in plugin packaging.

## [2.3.0] - 2026-05-15

First release with measured benchmark results across four frontier models, closing the loop from "we wrote skill descriptions" to "we proved they route correctly."

### Added

#### Stage 2 router benchmark, executed end-to-end

- 600 of 600 runs completed across `composer-2`, `claude-opus-4-7`, `gpt-5.5`, `gemini-3.1-pro` at 3 replications per (prompt, model). Initial v2.2.0 baseline at `researcher/benchmarks/router/results-published/2026-05-15.md` (566 of 600 due to the v1 runner dying); updated run after the description fixes at `researcher/benchmarks/router/results-published/2026-05-15-v2.md` with full delta-vs-baseline table.
- 50 ground-truth router prompts at `researcher/benchmarks/router/prompts.jsonl` covering positive controls, adversarial boundary pairs, combined-skill prompts, and negative controls.
- `researcher/scripts/render_router_report.py` with `--baseline` flag for delta reports.
- `researcher/benchmarks/router/results-published/README.md` explains the committed-summary vs gitignored-raw split.

#### Hardened SDK runner (`researcher/benchmarks/sdk-runner/src/`)

- **Resume**: scans the destination directory on startup and skips plan items that already have a per-run JSON. A killed sweep can be picked up exactly where it stopped; no wasted credits, no duplicate runs.
- **Bounded parallelism**: `--concurrency N` runs N agent calls simultaneously. Cuts the 600-run sweep from ~60 minutes (sequential) to ~15 minutes (concurrency=4) with identical correctness.
- **Per-run progress logging**: every completed run prints `[N/total] model prompt rep=R status durationMs T1 ETA=duration`. The v1 sweep silently stalled at 566 of 600 with no signal; the v2 sweep would have surfaced the cause immediately.
- **Format-failure retry**: transient empty or unparsable SDK responses are retried once before being recorded as format failures. This was added after the May 19 sweep produced transient blank outputs that succeeded on rerun.
- `runConcurrently` helper in `common.ts`, reusable by future runners.

#### Skill description rewrites (data-driven)

Targeted at the two routing failures the v2.2.0 baseline benchmark surfaced:

- `context-fundamentals`: rewrote to be unambiguously about conceptual foundations and explicitly route operational work to the specialized skills. Top-1 rate went from **0.255 to 0.489** (+23.4pp).
- `project-development`: tightened with explicit cross-references to `tool-design`. Top-1 rate went from **0.750 to 1.000** (now perfect routing).
- `tool-design`: tightened with explicit cross-references to `project-development`. Top-1 rate went from **0.729 to 0.807** (+7.8pp).

#### Skill body alignment with new descriptions

The router benchmark only sees frontmatter `description` because `settingSources: []` excludes the SKILL.md body. The first description rewrite pass left the bodies (`When to Activate`, `Practical Guidance`, `Integration`) claiming the broader pre-rewrite scope, which would have steered the agent toward operational work the moment the skill actually activated in production. Aligned the bodies in a follow-up pass:

- `context-fundamentals` body: rewrote `When to Activate` to list conceptual triggers and explicit do-not-activate routing; removed the operational `File-System-Based Access` and `Context Budgeting` practical-guidance sections (owned by `filesystem-context` and `context-optimization` respectively); replaced with conceptual application advice plus a reading-order recommendation for new contributors; rewrote `Integration` as an explicit routing map across all 14 sibling skills. Internal version bump 2.0.0 -> 2.1.0.
- `tool-design` body: rewrote `When to Activate` to anchor on the unit of work (single tool or tool catalog) and listed adjacent decisions owned by `project-development`, `multi-agent-patterns`, `context-optimization`; rewrote `Integration` with explicit routing reasons. Internal version bump 2.0.0 -> 2.1.0.
- `project-development` body: rewrote `When to Activate` to anchor on project shape and pipeline; listed adjacent decisions owned by `tool-design`, `context-optimization`, `multi-agent-patterns`, `harness-engineering`; rewrote `Integration` with explicit routing reasons. Internal version bump 1.1.0 -> 1.2.0.

The body changes do not affect router-benchmark numbers (the router sees only descriptions) but they do affect what the agent loads when these skills activate. Stage 3 (effectiveness benchmark, which loads full bodies) is the right place to measure the impact of this alignment.

#### Corpus-wide skill hardening pass

After the targeted three-skill body alignment, every published skill was audited against the same standard: explicit ownership boundary, `Do not activate` routing, executable practical guidance, examples, gotchas, integration boundaries, mechanism coverage, claim provenance, and activation fixtures.

- Updated all 15 skill bodies with scoped improvements, including structural fixes for `bdi-mental-states` and `hosted-agents`, stronger negative routing across older skills, clearer examples for context failure modes, and claim-backed wording for volatile benchmark statements.
- Expanded `researcher/mechanisms/registry.jsonl` from 5 to 16 accepted mechanisms so every published skill owns at least one machine-readable behavior pattern.
- Expanded claim provenance from 6 to 12 records and replaced vague run-summary sources with concrete repo paths for BrowseComp, RULER/lost-in-middle, compression, d0, Latent Briefing, memory, and tool-output claims.
- Expanded activation regression coverage from 14 to 19 cases so every skill has deterministic routing coverage, including `bdi-mental-states`, `context-degradation`, `hosted-agents`, `latent-briefing`, and `multi-agent-patterns`.
- Tightened `validate_repo.py --strict` so `Core Concepts`, `Practical Guidance`, `Examples`, `References`, and explicit non-activation boundaries are now enforced rather than optional.
- Updated `template/SKILL.md` with the new corpus-wide standard: body/frontmatter alignment, mechanism registration, executable guidance, and `claim-*` provenance for volatile claims.
- Re-ran the no-API gates after the pass: `validate_repo.py --strict` passed with 0 errors / 0 warnings; `skill_health.py --strict --no-history` improved from corpus score 0.8111 / 2 flagged skills to 0.9117 / 0 flagged skills; `check_activation_cases.py` passed 19/19; `run_benchmarks.py` passed 3 checks and 7 adversarial scenarios.
- Re-ran the paid Stage 2 router benchmark after the corpus-wide pass: 600/600 usable records, 0 format failures after retrying transient format failures, published at `researcher/benchmarks/router/results-published/2026-05-19.md`. Per-model top-1: Gemini 0.920, Composer 0.913, GPT-5.5 0.913, Claude Opus 4.7 0.840. Remaining failures are concentrated in known ambiguous/negative-control prompts (`p046`, `p048`) and the `context-fundamentals` catch-all boundary.

#### Eleven new boundary regression cases

`researcher/fixtures/activation-cases.jsonl` grew from 8 to 19 cases. The first six new cases target specific confusions observed in the v2.2.0 baseline:

- `activation-fundamentals-vs-degradation`, `activation-fundamentals-onboarding`, `activation-fundamentals-vs-optimization`
- `activation-tool-vs-project-structured-output`, `activation-tool-individual-tool`, `activation-tool-consolidation`

These act as a tripwire so any future description change is held accountable.

The corpus-wide pass added five more cases for previously uncovered skills:

- `activation-bdi-vs-memory`
- `activation-degradation-poisoning`
- `activation-hosted-vs-harness`
- `activation-latent-briefing-vs-memory`
- `activation-multi-agent-topology`

#### Stage 1 skill health (still no API cost)

- `researcher/scripts/skill_health.py`: per-skill structural scoring. Initial corpus baseline: 0.8111 aggregate, 2 of 15 skills flagged (`bdi-mental-states` for missing required section, `hosted-agents` for multiple structural issues). After the corpus-wide hardening pass: 0.9117 aggregate, 0 flagged skills.
- Output at `researcher/reports/skill-health.json` (gitignored runtime artifact) + optional append to `skill-health-history.jsonl`.

### Changed

- Version bumped 2.2.0 -> 2.3.0 across `.claude-plugin/marketplace.json`, `.plugin/plugin.json`, root `SKILL.md`.
- `researcher/benchmarks/PLAN.md` status table reflects Stage 0/1/2 shipped, Stage 3/4 still scaffolded.

### Headline measured results

Per-model top-1 accuracy (baseline -> new descriptions, 600-run sweep at seed=1, fixture sha 8f974d9):

| Model | Baseline | New | Delta |
| --- | --- | --- | --- |
| composer-2 | 0.888 | 0.913 | +2.5pp |
| gpt-5.5 | 0.886 | 0.913 | +2.7pp |
| gemini-3.1-pro | 0.886 | 0.925 | +3.9pp |
| claude-opus-4-7 | 0.886 | 0.867 | -2.0pp |

Per-skill top-1 rate change for the three skills targeted by description rewrites:

| Skill | Baseline | New | Delta |
| --- | --- | --- | --- |
| `context-fundamentals` | 0.255 | 0.489 | +23.4pp |
| `project-development` | 0.750 | 1.000 | +25pp |
| `tool-design` | 0.729 | 0.807 | +7.8pp |

Format compliance: 99.5% (3 failures, all Gemini). Latency: Gemini ~9.1s median, others 3.3-4.2s. Total sweep cost approximately 7.20 USD against the 15 USD budget cap.

### Honest scope caveats

- `context-fundamentals` improved a lot but is still the weakest skill (0.489 top-1). Remaining failures route to `project-development` for generic onboarding prompts. One more description pass may push it past 0.75.
- Two prompts remain at 0.00 across all models: p046 (Python reformatting, negative control) and p048 (evaluate KV compaction, genuinely ambiguous). Should be re-labeled or removed from positive-routing tests.
- `advanced-evaluation` looks regressed (-18.3pp) but is largely an artifact of the v2.2.0 baseline missing 11 attempts when the runner died at 566/600. Absolute correct count: 48 baseline -> 47 new.
- Stage 3 (real agent tasks with and without skills loaded) is still scaffolded but not executed; that is the next investment.
- No LLM-judge adapter for the run state machine. No automated source discovery beyond manual seed.

## [2.2.0] - 2026-05-15

### Added

#### Researcher operating system

- **Mechanism registry** (`researcher/mechanisms/registry.jsonl`) seeded with five accepted mechanisms (`locked-editable-surfaces`, `durable-research-thread`, `deterministic-first-validation`, `structured-novelty-gate`, `pairwise-skill-revision`).
- **Mechanism ledgers** (`researcher/mechanisms/ledgers/accepted.jsonl`, `rejected.jsonl`) for append-only promotion events.
- **Claim provenance** (`researcher/claims/index.jsonl`) for six volatile or benchmark-backed claims across `evaluation`, `multi-agent-patterns`, `context-optimization`, `memory-systems`, `advanced-evaluation`, and `harness-engineering`.
- **Corpus index** (`researcher/corpus/index.json`) mapping skills to activation scenarios, mechanism IDs, and claim IDs.
- **Activation regression fixtures** (`researcher/fixtures/activation-cases.jsonl`) covering high-risk skill-boundary pairs.
- **Adversarial benchmark harness** (`researcher/benchmarks/scenarios/adversarial.jsonl` + goldens) with seven scenarios that try to game the loop.
- **Benchmark history** (`researcher/reports/benchmark-history.jsonl`) for longitudinal trend tracking.
- **Pairwise revision rubric and script** (`researcher/rubrics/pairwise-skill-revision.md`, `researcher/scripts/compare_skill_revisions.py`).
- **Run state machine** in `run-state.json` with explicit transitions: `initialized -> retrieved -> evaluated -> proposed -> novelty_checked -> validated -> pr_ready -> closed`.

#### Continuous loop

- **Queue infrastructure** (`researcher/queue/`): inbox, parked, done, quarantine.
- **Orchestration config** (`researcher/orchestration/config.json`) with daily/active/parked/failure budgets.
- **Discovery feeder** (`researcher/scripts/loop_discover.py`) reading from `researcher/discovery/manual-seed.jsonl`.
- **Loop step orchestrator** (`researcher/scripts/loop_step.py`) that reaps closed runs, pulls from inbox, retrieves via stdlib `urllib`, and parks at human-review gates.
- **Daily ops** (`researcher/scripts/loop_daily.py`) running validators, benchmarks, activation cases, and writing dated snapshots.
- **Status dashboard** (`researcher/scripts/loop_status.py`) plus parked-review surface.
- **launchd service definitions** (`researcher/orchestration/launchd/`) with install/uninstall scripts and per-script wrappers.
- **Continuous operation runbook** (`researcher/runbooks/continuous-operation.md`).

#### Scripts

- `researcher/scripts/validate_run.py`: per-run publish readiness, skips closed runs.
- `researcher/scripts/research_loop.py` subcommands: `retrieve`, `evaluate`, `propose`, `novelty`, `validate-run`, `pr-ready`, `close`, `promote-mechanisms`.
- `researcher/scripts/check_activation_cases.py`: deterministic activation regression checker.
- `researcher/scripts/run_benchmarks.py`: runs deterministic gates, scenarios, optional history recording.
- `researcher/scripts/loop_common.py`: shared atomic-write helpers and `fcntl` locks.

#### CI

- `.github/workflows/validate.yml` runs `validate_repo.py --strict`, `run_benchmarks.py`, `check_activation_cases.py`, and Python compile checks on every push and PR.

### Changed

- Skill activation surface refactored from keyword triggers to task-boundary descriptions in frontmatter and README. Affected: all 14 published skills plus the example skills in `examples/`.
- `validate_repo.py` hardened: duplicate JSON keys, exact doc sync, rubric IDs, run artifacts, registry schema, evidence paths, partial-retrieval approvals, root-level raw provenance, claims schema, corpus index consistency, activation cases, benchmark scenarios.
- `novelty_check.py` now compares mechanism registry overlap as the primary signal, with corpus overlap secondary.
- Mechanism registry evidence may now reference claim IDs from `researcher/claims/index.jsonl` in addition to URLs and repo paths.

### Hardened

- All queue mutations use atomic temp-file `os.replace` and `fcntl` exclusive locks scoped per queue family.
- `read_jsonl` is tolerant: malformed lines quarantine to `researcher/reports/jsonl-quarantine/` rather than crashing the loop.
- `fetch_url` allows only `http(s)://` and re-checks scheme after redirect.
- Closed runs are automatically reaped from `parked.jsonl` and recorded in `done.jsonl`.
- Inbox lock now held through `init_run` so concurrent loop_step invocations cannot exceed budgets.
- URL deduplication normalizes case before hashing.

### Repository policy

- Active research runs under `researcher/runs/*/` are runtime state and not committed. The seed run `20260515-035228-executable-autonomous-research-frameworks` is kept as a worked-example fixture.
- Runtime queue and report files (`researcher/queue/*.jsonl`, `researcher/reports/{logs,snapshots,loop-events.jsonl,loop-failures.jsonl,status.md,parked-review.md}`, `researcher/queue/.locks/`) are gitignored.

### Out of scope for 2.2.0

- LLM-judge adapters for advancing `retrieved -> evaluated` automatically.
- Automated source discovery beyond the manual seed file (Parallel deep research and web search adapters are placeholders behind config toggles).
- Log rotation; benchmark history pruning.

## [2.1.0] - 2026-05-14

### Added

- `harness-engineering` skill: locked/editable surface model, durable threads, novelty gates, rollback, human approval boundaries.
- `researcher/` directory v1: source registry, content/skill/harness rubrics, source-evaluation JSON template, skill-proposal template, autonomous research loop runbook, PR readiness runbook.

## [2.0.0] - earlier

Baseline corpus of 13 skills distributed as a single Claude Code plugin.
