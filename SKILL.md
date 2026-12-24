---
name: context-engineering-collection
description: "Selects a context engineering skill for a concrete agent problem. Use when choosing between context management, coordination, runtime controls and evaluation."
---

# Choose a context engineering skill

Identify the next decision. Read the most relevant entrypoint below and only the resources it calls for. A routine request may need no skill. For a combined task, pass the first result into the next decision. Preserve the user's scope, permissions and required output.

## Identify the failure

| Request | Read |
| --- | --- |
| Explain what the model could see at a decision point | [context-fundamentals](skills/context-fundamentals/SKILL.md) |
| Find which step dropped the evidence a RAG answer needed | [retrieval-diagnostics](skills/retrieval-diagnostics/SKILL.md) |
| Diagnose distraction, stale beliefs or position effects | [context-degradation](skills/context-degradation/SKILL.md) |
| Decide which of several conflicting reports holds up | [evidence-reconciliation](skills/evidence-reconciliation/SKILL.md) |
| Recover unfinished work after a crash, timeout or takeover | [runtime-continuity](skills/runtime-continuity/SKILL.md) |

## Change the context

| Request | Read |
| --- | --- |
| Preserve task state through a shorter summary | [context-compression](skills/context-compression/SKILL.md) |
| Reduce cost or latency from repeated input, tools and history | [context-optimization](skills/context-optimization/SKILL.md) |
| Compare model and harness compaction policies on one workload | [compaction-control-profiling](skills/compaction-control-profiling/SKILL.md) |
| Implement bounded edits to the live context | [self-managed-context](skills/self-managed-context/SKILL.md) |
| Retrieve large outputs from files on demand | [filesystem-context](skills/filesystem-context/SKILL.md) |
| Retain, update or delete facts across sessions | [memory-systems](skills/memory-systems/SKILL.md) |
| Explore task-specific KV cache transfer in a controlled runtime | [latent-briefing](skills/latent-briefing/SKILL.md) |

## Design the work

| Request | Read |
| --- | --- |
| Decide whether a model belongs in a pipeline | [project-development](skills/project-development/SKILL.md) |
| Revise a tool's inputs, effects and errors | [tool-design](skills/tool-design/SKILL.md) |
| Apply a correction or cancellation to work in progress | [mid-run-steering](skills/mid-run-steering/SKILL.md) |
| Partition work or choose one owner | [multi-agent-patterns](skills/multi-agent-patterns/SKILL.md) |
| Write a launch brief and worker return contracts | [long-horizon-prompting](skills/long-horizon-prompting/SKILL.md) |
| Design remote workers and session isolation | [hosted-agents](skills/hosted-agents/SKILL.md) |
| Trace beliefs, goals and commitments in a formal model | [bdi-mental-states](skills/bdi-mental-states/SKILL.md) |

## Control and evaluate

| Request | Read |
| --- | --- |
| Bound a run with independent checks and rollback | [harness-engineering](skills/harness-engineering/SKILL.md) |
| Review persistent changes to instructions or capabilities | [instruction-surface-security](skills/instruction-surface-security/SKILL.md) |
| Compare changes to a self-editing agent or harness | [self-improvement-loops](skills/self-improvement-loops/SKILL.md) |
| Test the resulting state and measure failures | [evaluation](skills/evaluation/SKILL.md) |
| Calibrate a model judge for subjective criteria | [advanced-evaluation](skills/advanced-evaluation/SKILL.md) |

**Version**: 3.0.0-rc.3
