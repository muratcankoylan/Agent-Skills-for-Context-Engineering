# Draft a scoring rubric

Use [`executeGenerateRubric`](../../src/tools/evaluation/generate-rubric.ts) or [`EvaluatorAgent.generateRubric`](../../src/agents/evaluator.ts) to propose distinctions a reviewer can test. Choose one criterion. Define who reads the response, which evidence they have and what would make them change their rating.

## Prepare the request

The tool applies schema defaults before requesting a rubric. Call `GenerateRubricInputSchema.parse` locally to inspect the exact values before sending.

| Field | Direct call | Value if omitted during schema parsing |
| --- | --- | --- |
| `criterionName`, `criterionDescription` | Both required | No default |
| `domain` | Optional | Unspecified |
| `scale` | Optional, one of `1-3`, `1-5`, `1-10` | `1-5` |
| `includeExamples` | Optional boolean | `true` |
| `strictness` | Optional, one of `lenient`, `balanced`, `strict` | `balanced` |

This example assumes a TypeScript file in the example project root. The rubric call contacts the provider.

```typescript
import { GenerateRubricInputSchema, GenerateRubricOutputSchema, executeGenerateRubric } from './src/index.js';

const input = GenerateRubricInputSchema.parse({
  criterionName: 'Recovery instructions',
  criterionDescription: 'Can a replacement worker determine which request to check and why?',
  domain: 'Batch processing',
  scale: '1-3'
});
const result = GenerateRubricOutputSchema.parse(await executeGenerateRubric(input));
if (!result.success) throw new Error('Rubric generation failed');
const scores = result.levels.map(level => level.score).sort((a, b) => a - b);
if (scores.join(',') !== '1,2,3') throw new Error('Check level coverage');
console.log(result.levels, result.scoringGuidelines, result.edgeCases);
```

The generator requires one level for every integer in the requested range. It sorts the levels by score and treats a null example as absent. A failed request or incomplete rubric returns `success: false` and empty levels. Inspect example quality separately.

## Test adjacent scores

| Proposed level | Anchor for this task | Example |
| --- | --- | --- |
| 1 | The worker cannot identify the operation. | “Check the logs.” |
| 2 | The operation is identifiable but the reason for checking is missing. | “Check O41.” |
| 3 | The action, operation and reason are all clear. | “Look up O41 at the destination because the reply was lost and a retry could duplicate delivery.” |

Test a borderline answer that identifies O41 but cites a receipt for O40. A clear explanation can point to the wrong evidence. Require a separate identity check before allowing a retry. For factual accuracy, verify each consequential claim. For completeness, list the missing required steps. For clarity, ask whether a second worker can identify the next action.

Have reviewers score a small set independently, discuss disagreements at the boundaries and reserve different examples for calibration checks. Freeze the reviewed levels before comparing candidates. A generated rubric is a proposal for that review.
