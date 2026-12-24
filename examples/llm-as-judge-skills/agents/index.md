# Agent interfaces

The [TypeScript entrypoint](../src/agents/index.ts) exports the [evaluator](evaluator-agent/evaluator-agent.md). Its methods score a response, compare two candidates, propose a rubric, combine rubric generation with scoring or return a chat response. Supply the criteria yourself.

The [research agent](research-agent/research-agent.md) and [orchestrator](orchestrator-agent/orchestrator-agent.md) are proposed extensions. Their prompts and interfaces illustrate how an application could collect evidence and coordinate workers. The package supplies no running search or dispatch service.

## Choose where to evaluate

- For a sequential workflow, check the producer's artifact before its consumer starts. A missing source should keep a factual claim unresolved.
- For independent branches, preserve source identity before combining judgments. Two reviewers can inherit the same incorrect observation.
- For iterative refinement, identify the failed criterion and bound revisions. Rescore the changed artifact and recheck what previously passed.

When adding an agent, document its exported methods, dependencies, permission boundaries, cost limits and failure outcomes. Check that a fresh caller can use the documented interface from [the example root](../README.md).
