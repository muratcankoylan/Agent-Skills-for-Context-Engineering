# Score one response against named criteria

Use [`executeDirectScore`](../../src/tools/evaluation/direct-score.ts) or [`EvaluatorAgent.score`](../../src/agents/evaluator.ts) for questions that benefit from a judgment against explicit levels. For an exact quantity, source ID or delivered effect, compare against an independent record first.

## Prepare the request

Supply the original `prompt`, the candidate `response`, any permitted `context` and at least one criterion. Each criterion has a name, a description and a weight. The optional rubric supplies a scale (`1-3`, `1-5` or `1-10`) and a map of level descriptions shared across criteria.

The following example assumes a TypeScript file in the example project root. The scoring call contacts the provider.

```typescript
import { DirectScoreInputSchema, DirectScoreOutputSchema, executeDirectScore } from './src/index.js';

const request = DirectScoreInputSchema.parse({
  prompt: 'Explain how to resume the export.',
  response: 'Check the destination for operation O41 before retrying.',
  criteria: [
    { name: 'Clarity', description: 'Can a new worker identify the next step?', weight: 0.6 },
    { name: 'Specificity', description: 'Does the answer name the operation?', weight: 0.4 }
  ],
  rubric: { scale: '1-5' }
});

const result = DirectScoreOutputSchema.parse(await executeDirectScore(request));
if (!result.success) throw new Error('Scoring failed');
console.log(result.overallScore, result.weightedScore);
```

The scorer applies input defaults for omitted weights and for a rubric with no scale. Parsing locally also lets you inspect the request before sending. Use distinct names and weights between zero and one. At least one weight must be positive. The arithmetic mean includes every criterion. The weighted mean excludes the contribution of a zero-weight row.

## Check the evidence

The scorer requires exactly one integer score within the requested scale per named criterion and returns rows in request order. Each row should contain `criterion`, `score`, `maxScore`, `justification`, `evidence` and `improvement`. The summary contains an assessment, strengths, weaknesses and priorities. Metadata identifies the configured model, number of requested criteria and elapsed time.

For a clarity score of 4 and specificity score of 5, the arithmetic mean is 4.5 and the weighted mean is 4.4. A repeated clarity row leaves specificity unmeasured and invalidates the judgment. Invalid requests, provider failures and malformed results return `success: false`, empty scores and placeholder zeros. Keep that failure separate from rated answers.

A successful parse cannot establish whether the cited evidence exists. Check the relevant passage, compare the score with human judgments and test whether an equally accurate shorter answer receives a different rating. Keep the rubric fixed during comparison.
