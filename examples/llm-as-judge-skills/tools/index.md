# Evaluation tools

Use the [exported functions](../src/tools/evaluation/index.ts) for direct calls. The tool objects are available for an SDK integration. The live operations contact a model provider. A host must control access, data scope and cost.

| Operation | Direct function | Tool object |
| --- | --- | --- |
| [Score one answer](evaluation/direct-score.md) | `executeDirectScore` | `directScoreTool` |
| [Compare answers](evaluation/pairwise-compare.md) | `executePairwiseCompare` | `pairwiseCompareTool` |
| [Draft scoring levels](evaluation/generate-rubric.md) | `executeGenerateRubric` | `generateRubricTool` |

The pairwise function parses the input, validates each judgment and checks that criterion names agree. The scorer checks criterion coverage and range. The rubric generator checks that each level is present exactly once. Every function validates inputs before making a provider call. A successful result still needs review against the underlying evidence.

## Proposed extensions

[Web search](research/web-search.md), [URL reading](research/read-url.md) and [delegation](orchestration/delegate-to-agent.md) are design sketches. A host implementing them must decide which requests are permitted, what a timeout means and what evidence survives interruption.

For a new tool, document the exported name and the exact request, including defaults applied by a wrapper. Show how a caller distinguishes a missing result from a genuine negative result. Add a malformed input and a partial failure to an offline test before using it in a live workflow.
