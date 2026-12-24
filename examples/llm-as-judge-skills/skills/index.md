# Design notes for the judge example

These notes explain the example's design. The installable skills are in the [collection map](../../../SKILL.md).

| Design note | Question to answer | Current procedure |
| --- | --- | --- |
| [LLM evaluator](llm-evaluator/llm-evaluator.md) | Which errors matter to the consumer, and when should a reviewer intervene? | [Calibrate a judge](../../../skills/advanced-evaluation/SKILL.md) |
| [Context fundamentals](context-fundamentals/context-fundamentals.md) | Did the judge receive enough evidence to answer? | [Reconstruct the request](../../../skills/context-fundamentals/SKILL.md) |
| [Tool design](tool-design/tool-design.md) | Can callers distinguish a failed request from a negative verdict? | [Design tool contracts](../../../skills/tool-design/SKILL.md) |

The [tool index](../tools/index.md) lists available exports. Check the installed dependencies in [package.json](../package.json) before adapting a design sketch to a specific SDK version.
