# Prompt templates and runtime instructions

The Markdown templates illustrate prompt design. The evaluation functions build their own messages in TypeScript. Editing a template alone leaves live calls unchanged.

| Design example | Where to inspect the actual request |
| --- | --- |
| [Score a single response](evaluation/direct-scoring-prompt.md) | [Direct score implementation](../src/tools/evaluation/direct-score.ts) |
| [Compare responses](evaluation/pairwise-comparison-prompt.md) | [Pairwise implementation](../src/tools/evaluation/pairwise-compare.ts) |
| [Synthesize research](research/research-synthesis-prompt.md) | [Proposed research workflow](../agents/research-agent/research-agent.md) |
| [Coordinate agents](agent-system/orchestrator-prompt.md) | [Proposed orchestration workflow](../agents/orchestrator-agent/orchestrator-agent.md) |

To test a prompt change, capture the rendered request, model, scoring rules and raw reply for the same inputs before and after the edit. Include missing evidence, reversed order and an unchanged control. Check schema validity and human agreement separately. Never use a sample answer embedded in the template as an independent test label.
