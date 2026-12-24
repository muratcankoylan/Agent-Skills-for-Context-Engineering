import { generateText, tool } from 'ai';
import { z } from 'zod';
import { openai } from '@ai-sdk/openai';
import { config } from '../../config/index.js';

export const PairwiseCompareInputSchema = z.object({
  responseA: z.string().describe('First response to compare'),
  responseB: z.string().describe('Second response to compare'),
  prompt: z.string().describe('The original prompt both responses address'),
  context: z.string().optional().describe('Additional context'),
  criteria: z
    .array(z.string().trim().min(1))
    .min(1)
    .refine((names) => new Set(names).size === names.length, 'Criteria must be unique')
    .describe('Comparison criteria'),
  allowTie: z.boolean().optional().default(true).describe('Allow tie verdict'),
  swapPositions: z.boolean().optional().default(true).describe('Swap positions to reduce bias'),
});

export type PairwiseCompareInput = z.input<typeof PairwiseCompareInputSchema>;
type Request = z.output<typeof PairwiseCompareInputSchema>;

const verdict = z.enum(['A', 'B', 'TIE']);
const confidence = z.number().min(0).max(1);
const assessment = z.object({
  strengths: z.array(z.string()),
  weaknesses: z.array(z.string()),
});
const analysis = z.object({ responseA: assessment, responseB: assessment });
const comparison = z.array(
  z.object({
    criterion: z.string(),
    winner: verdict,
    aAssessment: z.string(),
    bAssessment: z.string(),
    reasoning: z.string().min(1),
  })
);
const judgment = z.object({
  comparison,
  analysis,
  result: z.object({ winner: verdict, confidence, reasoning: z.string().min(1) }),
});

const passSchema = judgment.shape.result.extend({
  order: z.enum(['AB', 'BA']),
  comparison,
  analysis,
});
type Pass = z.infer<typeof passSchema>;

const evidence = z.object({
  passes: z.array(passSchema),
  comparison,
  differentiators: z.array(z.string()),
  positionConsistency: z
    .object({
      consistent: z.boolean(),
      firstPassWinner: verdict,
      secondPassWinner: verdict,
      disputedCriteria: z.array(z.string()),
    })
    .optional(),
  metadata: z.object({
    evaluationTimeMs: z.number(),
    model: z.string(),
    positionsSwapped: z.boolean(),
  }),
});

export const PairwiseCompareOutputSchema = z.discriminatedUnion('success', [
  evidence.extend({
    success: z.literal(true),
    status: z.literal('judged'),
    winner: verdict,
    confidence,
    analysis,
  }),
  evidence.extend({
    success: z.literal(false),
    status: z.enum(['invalid', 'review']),
    winner: z.null(),
    confidence: z.null(),
    analysis: z.null(),
  }),
]);

export type PairwiseCompareOutput = z.infer<typeof PairwiseCompareOutputSchema>;

async function evaluatePair(input: Request, order: Pass['order']): Promise<Pass> {
  const { responseA, responseB, prompt, criteria, context, allowTie } = input;
  const swapped = order === 'BA';
  const [first, second] = swapped ? [responseB, responseA] : [responseA, responseB];
  const systemPrompt = `You are an expert evaluator comparing two AI responses.

IMPORTANT:
- Do NOT prefer responses because they are longer
- Do NOT prefer responses based on position (first vs second)
- Focus only on quality according to the criteria
- ${allowTie ? 'Ties are acceptable when responses are genuinely equivalent' : 'Choose A or B overall and for every criterion'}`;

  const userPrompt = `## Original Prompt
${prompt}

${context ? `## Context\n${context}\n` : ''}
## Response A
${first}

## Response B
${second}

## Criteria to Compare
${criteria.map((c, i) => `${i + 1}. ${c}`).join('\n')}

First analyze each response independently, then compare them.
Include every criterion exactly once using its exact name.
Respond with valid JSON:
{
  "analysis": {
    "responseA": { "strengths": [...], "weaknesses": [...] },
    "responseB": { "strengths": [...], "weaknesses": [...] }
  },
  "comparison": [
    {
      "criterion": "criterion name",
      "winner": "A" | "B" | "TIE",
      "aAssessment": "brief assessment of A",
      "bAssessment": "brief assessment of B",
      "reasoning": "why this winner"
    }
  ],
  "result": {
    "winner": "A" | "B" | "TIE",
    "confidence": 0.0-1.0,
    "reasoning": "overall reasoning"
  }
}`;

  const result = await generateText({
    model: openai(config.openai.model),
    system: systemPrompt,
    prompt: userPrompt,
    temperature: 0.3,
  });

  const parsed = judgment.parse(JSON.parse(result.text));
  const byName = new Map(parsed.comparison.map((row) => [row.criterion, row]));
  if (parsed.comparison.length !== criteria.length || !criteria.every((name) => byName.has(name))) {
    throw new Error('Expected one assessment per requested criterion');
  }

  function originalId(slot: Pass['winner']): Pass['winner'] {
    if (slot === 'TIE' && !allowTie) throw new Error('Tie disabled');
    if (!swapped || slot === 'TIE') return slot;
    return slot === 'A' ? 'B' : 'A';
  }

  // Map structured fields only. Preserve the judge's words in their displayed order.
  return {
    order,
    ...parsed.result,
    winner: originalId(parsed.result.winner),
    analysis: swapped
      ? { responseA: parsed.analysis.responseB, responseB: parsed.analysis.responseA }
      : parsed.analysis,
    comparison: criteria.map((name) => {
      const row = byName.get(name)!;
      return {
        ...row,
        winner: originalId(row.winner),
        aAssessment: swapped ? row.bAssessment : row.aAssessment,
        bAssessment: swapped ? row.aAssessment : row.bAssessment,
      };
    }),
  };
}

export async function executePairwiseCompare(
  input: PairwiseCompareInput
): Promise<PairwiseCompareOutput> {
  const startTime = Date.now();
  const passes: Pass[] = [];
  const metadata = () => ({
    evaluationTimeMs: Date.now() - startTime,
    model: config.openai.model,
    positionsSwapped: passes.length === 2,
  });
  const unresolved = {
    success: false as const,
    winner: null,
    confidence: null,
    analysis: null,
    comparison: [],
    differentiators: [],
    passes,
  };

  try {
    const request = PairwiseCompareInputSchema.parse(input);
    passes.push(await evaluatePair(request, 'AB'));
    if (request.swapPositions) passes.push(await evaluatePair(request, 'BA'));
  } catch {
    return { ...unresolved, status: 'invalid', metadata: metadata() };
  }

  const [first, second] = passes;
  let positionConsistency;
  if (second) {
    // Both passes are now aligned to the caller's criterion order and original IDs.
    const disputedCriteria = first.comparison
      .filter((row, i) => row.winner !== second.comparison[i].winner)
      .map((row) => row.criterion);
    positionConsistency = {
      consistent: first.winner === second.winner && disputedCriteria.length === 0,
      firstPassWinner: first.winner,
      secondPassWinner: second.winner,
      disputedCriteria,
    };
    if (!positionConsistency.consistent) {
      return { ...unresolved, status: 'review', positionConsistency, metadata: metadata() };
    }
  }

  return {
    success: true,
    status: 'judged',
    winner: first.winner,
    confidence: second
      ? Math.round((first.confidence + second.confidence) * 50) / 100
      : first.confidence,
    comparison: first.comparison,
    analysis: first.analysis,
    differentiators: first.comparison
      .filter((row) => row.winner !== 'TIE')
      .map((row) => `${row.criterion}: Response ${row.winner} wins - ${row.reasoning}`),
    passes,
    positionConsistency,
    metadata: metadata(),
  };
}

export const pairwiseCompareTool = tool({
  description:
    'Compare responses on subjective criteria. Review conflicting judgments before choosing a winner.',
  parameters: PairwiseCompareInputSchema,
  execute: executePairwiseCompare,
});
