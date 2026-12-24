# Use the evaluator

The [agent entrypoint](../../src/agents/index.ts) exports `EvaluatorAgent` and a default instance named `evaluatorAgent`. Both call the same [implementation](../../src/agents/evaluator.ts). Select the method according to what the caller will do with the result. All methods can send data to the configured provider.

| Method | Input | Check before using the result |
| --- | --- | --- |
| `score` | [Direct scoring request](../../tools/evaluation/direct-score.md) | Require success, one valid row per requested criterion and supporting evidence. |
| `compare` | [Pairwise request](../../tools/evaluation/pairwise-compare.md) | Read `success` and `status` before using the winner. Retain valid passes when a second pass fails. |
| `generateRubric` | [Parsed rubric request](../../tools/evaluation/generate-rubric.md) | Check adjacent levels on difficult examples. A generated scale still needs review. |
| `evaluateWithGeneratedRubric` | Response, original prompt and an array of criteria | The wrapper requests a rubric per criterion concurrently, checks each result and binds its levels to that criterion. A single failed rubric prevents the scoring call. |
| `chat` | A string | Returns text and usage. The response has no structured verdict. |

## Review a failed comparison

Suppose the first order favors response A for clarity. The second order also favors A overall, but its clarity row favors B after remapping. Retain the original prompt, both answers, both passes and the disputed row. Route the disagreement for review. A successful status from the provider only indicates that a response arrived.

For a comparison where each criterion needs a different scale, generate and review the rubrics independently and call `score` separately. The convenience wrapper uses a five-point scale for every criterion. Account for one generation per criterion before its single scoring call. Its successful scoring metadata covers the last call only.

## Configuration

The [shared configuration](../../src/config/index.ts) reads `OPENAI_MODEL`. The three evaluation tools use that setting directly. The agent constructor's model and temperature options affect `chat` only. A zero temperature falls back to 0.3 in that method. The declared `maxTokens` option is unused. Set limits externally and record the actual model and call count.
