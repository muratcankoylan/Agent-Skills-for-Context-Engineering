# Agent Skills for Context Engineering

A collection of skills for coding agents that build and debug other agents. Give your agent a trace, the code that assembled the model's input and a failing task. Use the skills to find what went wrong, change the harness and check the result.

[Download the 3.0 preview](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering/releases/download/v3.0.0-rc.4/context-engineering-3.0.0-rc.4.zip) · [Install](#install) · [Find a skill](#find-a-skill) · [Upgrade from version 2](CHANGELOG.md#migration-and-rollback)

## Start with a failed run

Three workers report that a customer received a notice. All three read the same log line, written just before the request left the queue. The worker that sent it crashed. A replacement is about to try again.

An agent with access to the harness can change where it records success. First it needs to establish what happened to the original request. Give it a redacted trace and this task.

> Trace each report to the observation behind it. Identify the last confirmed effect and any work that can safely continue. Reproduce the lost reply in a local test. Patch the worker so a restart cannot send a second notice. Show that an unrelated, unsent notice still goes out. Keep external delivery disabled.

Two skills cover that investigation. [Evidence reconciliation](skills/evidence-reconciliation/SKILL.md) traces the three reports back to one observation. [Runtime continuity](skills/runtime-continuity/SKILL.md) checks the destination for a matching receipt and asks what a retry can repeat. A service that deduplicates the database row may still deliver another notice.

If the user changes the audience during recovery, [mid-run steering](skills/mid-run-steering/SKILL.md) separates obsolete work from pending effects. If the worker never saw the policy exception that determines eligibility, [retrieval diagnostics](skills/retrieval-diagnostics/SKILL.md) locates the first loss. These are the four additions in version 3.

## Install

The [installation guide](INSTALL.md) covers individual skills, Claude Code, Cursor and custom harnesses. The plugin includes instructions, supporting references and optional Python helpers. No research service or model account is required to read the skills.

**Codex.** From a project where you want to try one skill, set the path to the extracted preview folder. The copy stops if that skill already exists.

```sh
collection=/absolute/path/to/context-engineering-3.0.0-rc.4
mkdir -p .agents/skills &&
  test ! -e .agents/skills/runtime-continuity &&
  test ! -L .agents/skills/runtime-continuity &&
  cp -R "$collection/skills/runtime-continuity" .agents/skills/
```

In a new session, ask the agent to use `$runtime-continuity` on a timeout with a missing receipt. The [installation check](INSTALL.md#one-skill-in-a-project) gives you two inputs and the expected change in behavior.

**Claude Code.** Pin the [marketplace](https://code.claude.com/docs/en/plugins/install) to the preview tag. For an extracted copy, use the local path in the [installation guide](INSTALL.md#the-collection-in-claude-code).

```text
/plugin marketplace add muratcankoylan/Agent-Skills-for-Context-Engineering#v3.0.0-rc.4
/plugin install context-engineering@context-engineering-marketplace
```

**Upgrading.** Existing skill names are unchanged. Back up local edits and replace complete directories. The [migration notes](CHANGELOG.md) cover changes to the scoring example, pairwise judge and report formats.

## Replay a decision

Run `python3 replay.py` from the extracted folder or a checkout with Python 3.10 or later. This optional exercise works offline.

A booking assistant inferred the correct answer even though its input omitted a policy exception. The customer then narrowed the audience. In the [walkthrough](REPLAY.md), restore the missing passage and rerun the same decision. Eligibility changes. The outstanding notice still needs a delivery check. The replay cannot stop workers or send messages.

## Find a skill

The [agent's decision map](SKILL.md) is also in the download. Choose the question that blocks the next step. Each link opens the instructions an agent receives after selection.

### Identify the failure

| Request | Read |
| --- | --- |
| Reconstruct the exact request a worker received | [context-fundamentals](skills/context-fundamentals/SKILL.md) |
| Locate a missing passage between source and rendered input | [retrieval-diagnostics](skills/retrieval-diagnostics/SKILL.md) |
| Test why a reader missed evidence it actually saw | [context-degradation](skills/context-degradation/SKILL.md) |
| Check whether reports rely on the same observation | [evidence-reconciliation](skills/evidence-reconciliation/SKILL.md) |
| Recover unfinished work after a crash, timeout or takeover | [runtime-continuity](skills/runtime-continuity/SKILL.md) |

### Change the context

| Request | Read |
| --- | --- |
| Preserve task state through a shorter summary | [context-compression](skills/context-compression/SKILL.md) |
| Reduce cost or latency from repeated input, tools and history | [context-optimization](skills/context-optimization/SKILL.md) |
| Measure when a model can safely decide to compact | [compaction-control-profiling](skills/compaction-control-profiling/SKILL.md) |
| Let a model edit its current context under runtime controls | [self-managed-context](skills/self-managed-context/SKILL.md) |
| Retrieve large outputs from files on demand | [filesystem-context](skills/filesystem-context/SKILL.md) |
| Resolve a correction across sessions or remove a stored fact | [memory-systems](skills/memory-systems/SKILL.md) |
| Explore task-specific KV cache transfer in a controlled runtime | [latent-briefing](skills/latent-briefing/SKILL.md) |

### Design the work

| Request | Read |
| --- | --- |
| Decide whether a model belongs in a pipeline | [project-development](skills/project-development/SKILL.md) |
| Specify tool inputs, partial effects and safe retries | [tool-design](skills/tool-design/SKILL.md) |
| Apply a correction or cancellation to work in progress | [mid-run-steering](skills/mid-run-steering/SKILL.md) |
| Weigh parallelism against handoff cost and shared failure | [multi-agent-patterns](skills/multi-agent-patterns/SKILL.md) |
| Specify what each worker should return and how to check it | [long-horizon-prompting](skills/long-horizon-prompting/SKILL.md) |
| Design remote workers and session isolation | [hosted-agents](skills/hosted-agents/SKILL.md) |
| Trace beliefs, goals and commitments in a formal model | [bdi-mental-states](skills/bdi-mental-states/SKILL.md) |

### Control and evaluate

| Request | Read |
| --- | --- |
| Set budgets, protect the verifier and recover interrupted trials | [harness-engineering](skills/harness-engineering/SKILL.md) |
| Review persistent changes to instructions or capabilities | [instruction-surface-security](skills/instruction-surface-security/SKILL.md) |
| Test whether a self-edit improves the next attempt on unseen work | [self-improvement-loops](skills/self-improvement-loops/SKILL.md) |
| Test the resulting state and measure failures | [evaluation](skills/evaluation/SKILL.md) |
| Calibrate a model judge for subjective criteria | [advanced-evaluation](skills/advanced-evaluation/SKILL.md) |

## What changed in the instructions

A short instruction can hide the most important engineering decision. “Retry with the same key” leaves out which effects the key covers, when it expires and who still owns the write. Each procedure now keeps those decisions close to the action. Longer examples, data formats and experiments live in the skill folder so the agent can open them as needed.

- [Memory](skills/memory-systems/references/implementation.md) works through the difference between when a fact was true and when a worker could have known it.
- [Context optimization](skills/context-optimization/references/optimization_techniques.md) shows why shortening a prompt can increase the cost of processing it again.
- [Worker coordination](skills/multi-agent-patterns/references/frameworks.md) follows a late result after a retry. A [test](researcher/scripts/tests/test_skill_examples.py) feeds the example back to the coordinator.
- [Harness engineering](skills/harness-engineering/references/trial-history.md) recovers a trial interrupted between scoring and adoption. [Self-improvement](skills/self-improvement-loops/references/search-protocol.md) checks whether a change helps on a new problem.

## How we evaluate the skills

A host can install a skill, pick it for the right request and still make the wrong change. We test these separately.

| Question | What to inspect |
| --- | --- |
| Is the installed copy complete? | [Inventory and compatibility](researcher/generated/corpus-summary.md), links resolved after extraction and [examples checked against code](researcher/scripts/tests/test_skill_examples.py) |
| Can an agent select the right procedure or decline all of them? | [Routing experiments](researcher/benchmarks/router/results-published/README.md) with neighboring tasks and ordinary requests |
| Did the procedure change the outcome? | [Matched tasks](researcher/benchmarks/effectiveness/README.md), including a [restart exercise](researcher/benchmarks/effectiveness/recovery/README.md) that counts destination effects |
| What did the rewrite preserve? | [Review by skill](researcher/benchmarks/effectiveness/retention/README.md) with historical versions, decisions to keep and known limits |

The earlier decision exercise was too easy. A worker without skills answered every question correctly. We kept those cases for regression testing. In the follow-up, all three implementations recovered the same batch without duplicating a notice. An additional timeout probe exposed a difference in how much work the agents left unfinished. The [evaluation plan](researcher/benchmarks/PLAN.md) explains what it would take to measure improvements across models and workloads.

## How research changes a skill

We expect more of the engineers building agent harnesses to be agents themselves. A worker proposing a change to memory, retrieval or coordination needs a way to challenge its own explanation. The [research workflow](researcher/README.md) keeps the source, competing explanations, earlier decisions and test results available across sessions.

The optional [discovery loop](researcher/runbooks/continuous-operation.md#discover-recent-preprints) queues curated sources and can search arXiv. A researcher checks the original evidence, compares it with [existing techniques](researcher/mechanisms/registry.jsonl) and proposes a testable change. A human reviews adoption. Installing the skills leaves this workflow off.

Read the [research review](docs/skill-design-and-evaluation.md) for the findings behind the procedures. To contribute a failure or improve the instructions, start with the [authoring guide](CONTRIBUTING.md) and [worked example](template/SKILL.md).

## Examples and further reading

The [example projects](examples/README.md) include a personal knowledge base, a model judge, a long-running task lab and an instruction loading test. Each has its own dependencies. The [documentation index](docs/README.md) separates current procedures from historical research notes.

## Related work and project history

[Meta Context Engineering via Agentic Skill Evolution](https://arxiv.org/abs/2601.21557) and [Agent Harness Engineering: A Survey](https://openreview.net/pdf/f358711a95aaaf61fdeffd4ef3fc60fba9b8da57.pdf) place this work in the broader literature.

[Ask DeepWiki](https://deepwiki.com/muratcankoylan/Agent-Skills-for-Context-Engineering) · [Earlier installation screenshot](https://github.com/user-attachments/assets/f79aaf03-fd2d-4c71-a630-7027adeb9bfe) · [Star history snapshot](https://github.com/user-attachments/assets/c9f88769-21b8-4762-9472-d4cf1fe1c802) · [Muratcan Koylan](https://x.com/muratcan) · [MIT license](LICENSE)
