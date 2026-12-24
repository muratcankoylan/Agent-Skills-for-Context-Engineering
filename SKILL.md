---
name: context-engineering-collection
description: "Selects a context engineering skill for a concrete agent problem. Use when choosing between context management, coordination, runtime controls and evaluation."
---

# Choose a context engineering skill

Start with the decision blocking progress. Read one procedure and follow its links only when the task needs them. If the user already specified the method, preserve it. An ordinary edit may need none of these skills.

**Choose by the missing evidence.** If a summary omits a correction, first check the source and what the reader received. A correction lost in retrieval calls for a different repair from one lost while writing the summary. If both survived, test whether the reader used them.

**Pass a result between workers.** Give the next worker the observation, the revision it covers and what remains uncertain. For example, “The destination confirms delivery for revision 8. The user changed the audience at revision 9. Keep the receipt, stop the queued reminder and check the audience before preparing a replacement.” The receipt establishes what happened. Permission for another send is a separate decision.

## Identify the failure

| Request | Read |
| --- | --- |
| Reconstruct the exact request a worker received | [context-fundamentals](skills/context-fundamentals/SKILL.md) |
| Locate a missing passage between source and rendered input | [retrieval-diagnostics](skills/retrieval-diagnostics/SKILL.md) |
| Test why a reader missed evidence it actually saw | [context-degradation](skills/context-degradation/SKILL.md) |
| Check whether reports rely on the same observation | [evidence-reconciliation](skills/evidence-reconciliation/SKILL.md) |
| Recover unfinished work after a crash, timeout or takeover | [runtime-continuity](skills/runtime-continuity/SKILL.md) |

## Change the context

| Request | Read |
| --- | --- |
| Preserve task state through a shorter summary | [context-compression](skills/context-compression/SKILL.md) |
| Reduce cost or latency from repeated input, tools and history | [context-optimization](skills/context-optimization/SKILL.md) |
| Measure when a model can safely decide to compact | [compaction-control-profiling](skills/compaction-control-profiling/SKILL.md) |
| Let a model edit its current context under runtime controls | [self-managed-context](skills/self-managed-context/SKILL.md) |
| Retrieve large outputs from files on demand | [filesystem-context](skills/filesystem-context/SKILL.md) |
| Resolve a correction across sessions or remove a stored fact | [memory-systems](skills/memory-systems/SKILL.md) |
| Explore task-specific KV cache transfer in a controlled runtime | [latent-briefing](skills/latent-briefing/SKILL.md) |

## Design the work

| Request | Read |
| --- | --- |
| Decide whether a model belongs in a pipeline | [project-development](skills/project-development/SKILL.md) |
| Specify tool inputs, partial effects and safe retries | [tool-design](skills/tool-design/SKILL.md) |
| Apply a correction or cancellation to work in progress | [mid-run-steering](skills/mid-run-steering/SKILL.md) |
| Weigh parallelism against handoff cost and shared failure | [multi-agent-patterns](skills/multi-agent-patterns/SKILL.md) |
| Specify what each worker should return and how to check it | [long-horizon-prompting](skills/long-horizon-prompting/SKILL.md) |
| Design remote workers and session isolation | [hosted-agents](skills/hosted-agents/SKILL.md) |
| Trace beliefs, goals and commitments in a formal model | [bdi-mental-states](skills/bdi-mental-states/SKILL.md) |

## Control and evaluate

| Request | Read |
| --- | --- |
| Set budgets, protect the verifier and recover interrupted trials | [harness-engineering](skills/harness-engineering/SKILL.md) |
| Review persistent changes to instructions or capabilities | [instruction-surface-security](skills/instruction-surface-security/SKILL.md) |
| Test whether a self-edit improves the next attempt on unseen work | [self-improvement-loops](skills/self-improvement-loops/SKILL.md) |
| Test the resulting state and measure failures | [evaluation](skills/evaluation/SKILL.md) |
| Calibrate a model judge for subjective criteria | [advanced-evaluation](skills/advanced-evaluation/SKILL.md) |

**Version**: 3.0.0-rc.4
