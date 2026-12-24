import { tool } from 'ai';
import { z } from 'zod';
import { openai } from '@ai-sdk/openai';
import { generateText } from 'ai';
import { config } from '../../config/index.js';

const CriterionSchema = z.object({
  name: z.string().trim().min(1).describe('Name of the criterion'),
  description: z.string().trim().min(1).describe('What this criterion measures'),
  weight: z.number().min(0).max(1).default(1).describe('Relative importance')
});

const RubricSchema = z.object({
  scale: z.enum(['1-3', '1-5', '1-10']).default('1-5'),
  levelDescriptions: z.record(z.string(), z.string()).optional()
});

export const DirectScoreInputSchema = z.object({
  response: z.string().refine(value => value.trim().length > 0).describe('The LLM response to evaluate'),
  prompt: z.string().refine(value => value.trim().length > 0).describe('The original prompt that generated the response'),
  context: z.string().optional().describe('Additional context'),
  criteria: z.array(CriterionSchema).min(1)
    .refine(rows => new Set(rows.map(row => row.name)).size === rows.length, 'Duplicate criteria')
    .refine(rows => rows.some(row => row.weight > 0), 'No positive weight')
    .describe('Evaluation criteria'),
  rubric: RubricSchema.optional()
});

export type DirectScoreInput = z.input<typeof DirectScoreInputSchema>;

export const DirectScoreOutputSchema = z.object({
  success: z.boolean(),
  scores: z.array(z.object({
    criterion: z.string(),
    score: z.number().int().positive(),
    maxScore: z.number(),
    justification: z.string().trim().min(1),
    evidence: z.array(z.string()),
    improvement: z.string()
  })),
  overallScore: z.number(),
  weightedScore: z.number(),
  summary: z.object({
    assessment: z.string(),
    strengths: z.array(z.string()),
    weaknesses: z.array(z.string()),
    priorities: z.array(z.string())
  }),
  metadata: z.object({
    evaluationTimeMs: z.number(),
    model: z.string(),
    criteriaCount: z.number()
  })
});

export type DirectScoreOutput = z.infer<typeof DirectScoreOutputSchema>;

const judgment = z.object({
  scores: z.array(DirectScoreOutputSchema.shape.scores.element.omit({ maxScore: true })),
  summary: DirectScoreOutputSchema.shape.summary,
});

export function scoreFailure(startTime: number, criteriaCount: number, reason: string): DirectScoreOutput {
  return {
    success: false, scores: [], overallScore: 0, weightedScore: 0,
    summary: { assessment: `Evaluation failed: ${reason}`, strengths: [], weaknesses: [], priorities: [] },
    metadata: { evaluationTimeMs: Date.now() - startTime, model: config.openai.model, criteriaCount }
  };
}

export async function executeDirectScore(request: DirectScoreInput): Promise<DirectScoreOutput> {
  const startTime = Date.now();
  const checked = DirectScoreInputSchema.safeParse(request);
  if (!checked.success) {
    return scoreFailure(startTime, Array.isArray(request?.criteria) ? request.criteria.length : 0, 'Invalid request');
  }
  const input = checked.data;
  const scale = input.rubric?.scale || '1-5';
  const maxScore = parseInt(scale.split('-')[1]);

  const systemPrompt = `You are an expert evaluator. Assess the response against each criterion.
For each criterion:
1. Find specific evidence in the response
2. Score according to the rubric (1-${maxScore} scale)
3. Justify your score
4. Suggest one improvement

Be objective and consistent. Base scores on explicit evidence.`;

  const userPrompt = `## Original Prompt
${input.prompt}

${input.context ? `## Context\n${input.context}\n` : ''}
## Response to Evaluate
${input.response}

## Criteria
${input.criteria.map((c, i) => `${i + 1}. **${c.name}** (weight: ${c.weight}): ${c.description}`).join('\n')}

${input.rubric?.levelDescriptions ? `## Rubric\n${Object.entries(input.rubric.levelDescriptions).map(([k, v]) => `- ${k}: ${v}`).join('\n')}` : ''}

Return exactly one score per criterion. Copy each name exactly and use an integer from 1 to ${maxScore}.
Respond with valid JSON matching this structure:
{
  "scores": [
    {
      "criterion": "criterion name",
      "score": 1,
      "evidence": ["quote or observation 1", "quote 2"],
      "justification": "why this score",
      "improvement": "specific suggestion"
    }
  ],
  "summary": {
    "assessment": "overall quality summary",
    "strengths": ["strength 1", "strength 2"],
    "weaknesses": ["weakness 1"],
    "priorities": ["most important improvement"]
  }
}`;

  try {
    const result = await generateText({
      model: openai(config.openai.model),
      system: systemPrompt,
      prompt: userPrompt,
      temperature: 0.3
    });

    const parsed = judgment.parse(JSON.parse(result.text));
    const byName = new Map(parsed.scores.map(row => [row.criterion, row]));
    if (parsed.scores.length !== input.criteria.length) throw new Error('Wrong score count');

    // Unique input names and an exact row count make duplicate and extra rows detectable.
    let weightedSum = 0;
    const scores = input.criteria.map(({ name, weight }) => {
      const row = byName.get(name);
      if (!row || row.score > maxScore) throw new Error('Missing or invalid score');
      weightedSum += row.score * weight;
      return { ...row, maxScore };
    });
    const totalWeight = input.criteria.reduce((sum, c) => sum + c.weight, 0);
    const overallScore = scores.reduce((sum, row) => sum + row.score, 0) / scores.length;
    const weightedScore = weightedSum / totalWeight;

    return {
      success: true,
      scores,
      overallScore: Math.round(overallScore * 100) / 100,
      weightedScore: Math.round(weightedScore * 100) / 100,
      summary: parsed.summary,
      metadata: {
        evaluationTimeMs: Date.now() - startTime,
        model: config.openai.model,
        criteriaCount: input.criteria.length
      }
    };
  } catch {
    return scoreFailure(startTime, input.criteria.length, 'Provider error or invalid judgment');
  }
}

export const directScoreTool = tool({
  description: `Evaluate a response by scoring it against specific criteria.
Use for objective evaluations like accuracy, completeness, clarity.
Returns structured scores with justifications.`,
  parameters: DirectScoreInputSchema,
  execute: executeDirectScore
});

