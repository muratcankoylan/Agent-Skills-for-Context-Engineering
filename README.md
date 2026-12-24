# Agent Skills for Context Engineering

Give a coding agent a specific harness problem. Ask it to find where evidence disappeared, revise work already in flight, or prove that the proposed fix survives a counterexample. Each skill names the decision, walks through a failure and gives the next worker a result it can check.

**3.0.0-rc.3** keeps the previous skill names and adds four procedures to the upstream collection. The [upgrade notes](CHANGELOG.md) cover helper and report changes. The [evidence review](docs/skill-design-and-evaluation.md) explains which research changed the procedures.

## Replay a decision

A booking assistant gave the correct answer, but the exception that justified it vanished before the reader saw it. Then the customer changed the audience. A worker is drafting a notice and another notice may already have been sent.

Run this from the extracted package or repository with Python 3.10 or later. It runs locally without credentials or service access.

```sh
python3 replay.py
```

The replay keeps the contact list, puts eligibility on hold, stops the old draft and publication plan, and directs the operator to check delivery of the outstanding notification. The [walkthrough](REPLAY.md) shows how to change a single observation and replay your own work graph. The program recommends actions. Only the runtime can stop a worker or enforce a revoked grant.

| If your agent says | Ask it to produce | Skill |
| --- | --- | --- |
| “The search returned the right document.” | The last step at which an entire proof was available, including any unauthorized material | [retrieval-diagnostics](skills/retrieval-diagnostics/SKILL.md) |
| “I told the workers to stop.” | The work still valid, obsolete attempts, actual effects and outstanding acknowledgements | [mid-run-steering](skills/mid-run-steering/SKILL.md) |
| “The previous session says it sent the request.” | A matching receipt or a bounded recovery action for the original operation | [runtime-continuity](skills/runtime-continuity/SKILL.md) |
| “Three agents agree.” | The observations behind the reports, their dependencies and the evidence that would change the conclusion | [evidence-reconciliation](skills/evidence-reconciliation/SKILL.md) |

**Try it in a coding agent.** Give the agent the two relevant skills, a redacted trace and the following task.

> Find the first decision our worker could no longer justify after the customer changed scope. Trace the missing evidence to the request the worker actually saw. Write one regression test for the stale action and one for unaffected work that should continue. Show me the failing test, the smallest harness change and the result of rerunning both tests. Leave external actions disabled.

## Install

For an **upgrade**, save the existing installation and local edits. Test the candidate in a fresh project before switching. Replace the complete skill directory or plugin as a unit so scripts and references match. Restore the earlier installation as a unit to roll back.

For a **local candidate**, copy one complete skill directory into a new project location. Run this from your consuming project and set `collection` to the absolute path to the extracted package or checkout.

```sh
collection=/path/to/Agent-Skills-for-Context-Engineering
mkdir -p .agents/skills
test ! -e .agents/skills/runtime-continuity &&
  cp -R "$collection/skills/runtime-continuity" .agents/skills/
```

Use `.agents/skills/` for [Codex](https://developers.openai.com/codex/skills/), `.claude/skills/` for Claude Code or `.cursor/skills/` for Cursor. Review bundled scripts before execution. Keep `references/` and `scripts/` beside `SKILL.md`. In Codex, name `$runtime-continuity` explicitly to test the selected skill. Automatic discovery varies by host. For a custom harness, start with the [decision map](SKILL.md), load the relevant entrypoint and fetch its resources on demand.

For **Claude Code** the following commands install the GitHub version. Local changes become available there only after publication. To test an extracted local copy, use its absolute directory path in place of the GitHub repository on the first line.

```text
/plugin marketplace add muratcankoylan/Agent-Skills-for-Context-Engineering
/plugin install context-engineering@context-engineering-marketplace
```

The [Claude marketplace](.claude-plugin/marketplace.json) bundles the collection under the [context-engineering plugin](.claude-plugin/plugin.json). Hosts that support [Open Plugins](https://open-plugins.com) can use the [Open Plugins manifest](.plugin/plugin.json). Choose one installation method per host to avoid duplicate entries.

## Find a skill

Start with the decision that blocks the next step. When several skills apply, pass along the smallest useful result, such as the failing request, the verified checkpoint or the evidence that changed the decision.

### Identify the failure

| Request | Read |
| --- | --- |
| Explain what the model could see at a decision point | [context-fundamentals](skills/context-fundamentals/SKILL.md) |
| Find which step dropped the evidence a RAG answer needed | [retrieval-diagnostics](skills/retrieval-diagnostics/SKILL.md) |
| Diagnose distraction, stale beliefs or position effects | [context-degradation](skills/context-degradation/SKILL.md) |
| Decide which of several conflicting reports holds up | [evidence-reconciliation](skills/evidence-reconciliation/SKILL.md) |
| Recover unfinished work after a crash, timeout or takeover | [runtime-continuity](skills/runtime-continuity/SKILL.md) |

### Change the context

| Request | Read |
| --- | --- |
| Preserve task state through a shorter summary | [context-compression](skills/context-compression/SKILL.md) |
| Reduce cost or latency from repeated input, tools and history | [context-optimization](skills/context-optimization/SKILL.md) |
| Compare model and harness compaction policies on one workload | [compaction-control-profiling](skills/compaction-control-profiling/SKILL.md) |
| Implement bounded edits to the live context | [self-managed-context](skills/self-managed-context/SKILL.md) |
| Retrieve large outputs from files on demand | [filesystem-context](skills/filesystem-context/SKILL.md) |
| Retain, update or delete facts across sessions | [memory-systems](skills/memory-systems/SKILL.md) |
| Explore task-specific KV cache transfer in a controlled runtime | [latent-briefing](skills/latent-briefing/SKILL.md) |

### Design the work

| Request | Read |
| --- | --- |
| Decide whether a model belongs in a pipeline | [project-development](skills/project-development/SKILL.md) |
| Revise a tool's inputs, effects and errors | [tool-design](skills/tool-design/SKILL.md) |
| Apply a correction or cancellation to work in progress | [mid-run-steering](skills/mid-run-steering/SKILL.md) |
| Partition work or choose one owner | [multi-agent-patterns](skills/multi-agent-patterns/SKILL.md) |
| Write a launch brief and worker return contracts | [long-horizon-prompting](skills/long-horizon-prompting/SKILL.md) |
| Design remote workers and session isolation | [hosted-agents](skills/hosted-agents/SKILL.md) |
| Trace beliefs, goals and commitments in a formal model | [bdi-mental-states](skills/bdi-mental-states/SKILL.md) |

### Control and evaluate

| Request | Read |
| --- | --- |
| Bound a run with independent checks and rollback | [harness-engineering](skills/harness-engineering/SKILL.md) |
| Review persistent changes to instructions or capabilities | [instruction-surface-security](skills/instruction-surface-security/SKILL.md) |
| Compare changes to a self-editing agent or harness | [self-improvement-loops](skills/self-improvement-loops/SKILL.md) |
| Test the resulting state and measure failures | [evaluation](skills/evaluation/SKILL.md) |
| Calibrate a model judge for subjective criteria | [advanced-evaluation](skills/advanced-evaluation/SKILL.md) |

## How skills are written and evaluated

Put the selection cue in the name and description. Start the body with the decision an agent needs to make. Write the expected artifact, the observation that changes the next action and the point where the agent must stop. Give one worked case and a near miss. Move detailed methods and volatile measurements into linked resources. See the [authoring template](template/SKILL.md) and [contributor guide](CONTRIBUTING.md).

| Question | Evidence | Limit |
| --- | --- | --- |
| Can a single skill be installed and read? | [Inventory and platform checks](researcher/generated/corpus-summary.md), package and link tests | Cannot establish task quality |
| Which skill would be selected? | [Activation fixtures](researcher/fixtures/activation-cases.jsonl) and a separate [model router](researcher/benchmarks/router/) | Label validation cannot measure selection. A forced ranking differs from host discovery. |
| Does the loaded skill help? | [Offline tasks and graders](researcher/benchmarks/effectiveness/) for matched attempts, including failures and changed inputs | A passed grader covers only the observed outcome. See the [pilot](docs/skill-design-and-evaluation.md#pilot-results). |
| Can an agent improve its own harness? | [Research workflow](researcher/README.md), isolated candidates, independently checked outcomes and human review | More iterations can overfit an exposed evaluator. |

Read the [current selection and composition report](researcher/benchmarks/router/results-published/rc3.md) before interpreting the results. In this small pilot, all conditions solved the new decision tasks after a grader correction, including the worker with no skills. The package gives an agent repeatable tools. The pilot could not establish an improvement in task success.

The [baseline](researcher/benchmarks/router/results-published/2026-05-15.md), [description revision](researcher/benchmarks/router/results-published/2026-05-15-v2.md) and [follow-up](researcher/benchmarks/router/results-published/2026-05-19.md) measured earlier catalogs. The first run ended early. Those numbers describe a different routing experiment and cannot establish a benefit for this candidate.

## From research to a proposed change

The file-based [researcher](researcher/) workflow lets an agent resume an investigation without the original conversation. Start with a failure, retrieve the original source, grade its evidence, compare the proposed behavior with [existing mechanisms](researcher/mechanisms/registry.jsonl), then test the smallest change. Keep [claim provenance](researcher/claims/index.jsonl) and [skill ownership](researcher/corpus/index.json) auditable. A reviewer decides whether to promote a mechanism.

The [continuous loop](researcher/runbooks/continuous-operation.md) reads a curated seed list. An [optional arXiv query](researcher/runbooks/continuous-operation.md#discover-recent-preprints) adds recent preprints. Retrieval is a separate permission. Source assessment, effectiveness trials and release approval are separate steps. Installing a skill does not install the scheduler.

## Examples

- [Long-horizon prompt lab](examples/long-horizon-prompt-lab/) compares launch briefs against an authoring rubric.
- [Instruction surface smoke test](examples/instruction-surface-smoke-test/) checks what a fresh session can inherit.
- [Digital brain](examples/digital-brain-skill/HOW-SKILLS-BUILT-THIS.md) maps design choices to skills.
- [Interleaved thinking](examples/interleaved-thinking/) explores learning from failure traces.
- [LLM judge tools](examples/llm-as-judge-skills/) illustrate a separate TypeScript evaluation implementation.
- [X to book](examples/x-to-book-system/) and the [book fine-tuning pipeline](examples/book-sft-pipeline/) illustrate synthesis and batch processing.

These are separate projects with their own dependencies and assumptions. Review their setup and external service requirements before use.

## Related work and project history

[Meta Context Engineering via Agentic Skill Evolution](https://arxiv.org/abs/2601.21557) and [Agent Harness Engineering: A Survey](https://openreview.net/pdf/f358711a95aaaf61fdeffd4ef3fc60fba9b8da57.pdf) place this work in the broader literature.

[Ask DeepWiki](https://deepwiki.com/muratcankoylan/Agent-Skills-for-Context-Engineering) · [Earlier installation screenshot](https://github.com/user-attachments/assets/f79aaf03-fd2d-4c71-a630-7027adeb9bfe) · [Star history snapshot](https://github.com/user-attachments/assets/c9f88769-21b8-4762-9472-d4cf1fe1c802) · [Muratcan Koylan](https://x.com/muratcan) · [MIT license](LICENSE)
