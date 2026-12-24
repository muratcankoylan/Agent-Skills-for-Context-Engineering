import { beforeEach, describe, expect, it, vi } from 'vitest';
import {
  DirectScoreOutputSchema, EvaluatorAgent, executeDirectScore, executeGenerateRubric,
  GenerateRubricOutputSchema,
} from '../src/index.js';

const generateText = vi.hoisted(() => vi.fn());
vi.mock('ai', () => ({ generateText, tool: (definition: unknown) => definition }));
vi.mock('@ai-sdk/openai', () => ({ openai: () => 'mock' }));

const criteria = [
  { name: 'Clarity', description: 'Explain the next action', weight: 0 },
  { name: 'Evidence', description: 'Identify the matching receipt', weight: 0.5 },
];
const input = { response: 'Check O7 at the destination.', prompt: 'Recover a write', criteria };
const rubricInput = { criterionName: 'Clarity', criterionDescription: 'Explain the next action' };
const agent = new EvaluatorAgent();
const row = (criterion: string, score: number) => ({
  criterion, score, justification: 'Names a lookup', evidence: ['Check O7'], improvement: 'Name the account',
});
const a = row('Clarity', 5);
const b = row('Evidence', 2);
const summary = { assessment: 'Check the receipt', strengths: [], weaknesses: [], priorities: [] };

function rubric(name: string, scores = [1, 2, 3, 4, 5]) {
  return {
    levels: scores.map(score => ({
      score, label: 'Level', description: `${name} anchor ${score}`,
      characteristics: ['Readability'], example: null,
    })),
    scoringGuidelines: ['Inspect the reply'], edgeCases: [],
  };
}

function reply(data: unknown) {
  generateText.mockResolvedValueOnce({ text: JSON.stringify(data) });
}

describe('scoring without a provider', () => {
  beforeEach(() => { generateText.mockReset(); });

  it('keeps zero weight in the weighted mean and maps reordered results by name', async () => {
    reply({ scores: [b, a], summary });
    const result = await executeDirectScore(input);
    expect(result).toMatchObject({ success: true, weightedScore: 2, overallScore: 3.5 });
    expect(result.scores.map(s => s.criterion)).toEqual(['Clarity', 'Evidence']);
    expect(DirectScoreOutputSchema.parse(result)).toEqual(result);
  });

  it('rejects invalid inputs before paying for scoring or generating rubrics', async () => {
    for (const bad of [[], [criteria[0]], [criteria[1], { ...criteria[1], name: ' Evidence ' }],
      [{ ...criteria[1], name: '  ' }], [{ ...criteria[1], weight: -1 }]]) {
      for (const result of [await executeDirectScore({ ...input, criteria: bad }),
        await agent.evaluateWithGeneratedRubric(input.response, input.prompt, bad)]) {
        expect(result).toMatchObject({ success: false, scores: [], weightedScore: 0 });
        expect(DirectScoreOutputSchema.parse(result)).toEqual(result);
      }
    }
    expect((await executeGenerateRubric({ ...rubricInput, criterionName: '' })).success).toBe(false);
    expect((await executeDirectScore({ ...input, prompt: ' ' })).success).toBe(false);
    expect(generateText).not.toHaveBeenCalled();
  });

  it('rejects a missing, duplicate, unknown, extra, malformed or out-of-range score', async () => {
    for (const scores of [[a], [a, a], [a, row('Other', 1)], [a, b, a],
      [a, { ...b, evidence: 7 }], [a, { ...b, score: '2' }], [a, { ...b, score: 2.5 }],
      [a, { ...b, score: 0 }], [a, { ...b, score: 6 }]]) {
      reply({ scores, summary });
      const result = await executeDirectScore(input);
      expect(result).toMatchObject({ success: false, scores: [], overallScore: 0, weightedScore: 0 });
      expect(DirectScoreOutputSchema.parse(result)).toEqual(result);
    }
    reply({ scores: [a, b], summary });
    expect((await executeDirectScore({ ...input, rubric: { scale: '1-3' } })).success).toBe(false);
    reply({ scores: [a, b] });
    expect((await executeDirectScore(input)).success).toBe(false);
  });

  it('applies rubric defaults and rejects missing, duplicate, invalid or malformed levels', async () => {
    reply(rubric('Clarity'));
    const result = await executeGenerateRubric(rubricInput);
    expect(result).toMatchObject({ success: true, scale: { min: 1, max: 5 } });
    expect(GenerateRubricOutputSchema.parse(result)).toEqual(result);
    for (const invalid of [rubric('C', [1, 2, 3, 4]), rubric('C', [1, 2, 3, 3, 5]),
      rubric('C', [1, 2, 3, 4, 6]), { ...rubric('C'), levels: [{}] }, { ...rubric('C'), edgeCases: null }]) {
      reply(invalid);
      const bad = await executeGenerateRubric(rubricInput);
      expect(bad).toMatchObject({ success: false, levels: [] });
      expect(GenerateRubricOutputSchema.parse(bad)).toEqual(bad);
    }
  });

  it('provides separate generated anchors for both criteria in the scoring request', async () => {
    reply(rubric('First'));
    reply(rubric('Second'));
    reply({ scores: [a, b], summary });
    const result = await agent.evaluateWithGeneratedRubric(input.response, input.prompt, criteria);
    expect(result).toMatchObject({ success: true, weightedScore: 2 });
    expect(generateText).toHaveBeenCalledTimes(3);
    const prompt = generateText.mock.calls[2][0].prompt;
    const [first, second] = prompt.split('**Evidence**');
    expect(first).toContain('**Clarity**');
    for (let i = 1; i <= 5; i++) {
      expect(first).toContain(`First anchor ${i}`);
      expect(second).toContain(`Second anchor ${i}`);
    }
  });

  it('preserves failure shapes on invalid JSON and provider errors', async () => {
    generateText.mockResolvedValueOnce({ text: '{' });
    generateText.mockRejectedValueOnce(new Error('Unavailable'));
    expect(await executeDirectScore(input)).toMatchObject({ success: false, scores: [], overallScore: 0 });
    expect(await executeGenerateRubric(rubricInput)).toMatchObject({ success: false, levels: [] });
  });

  it('does not request scoring when a required rubric fails', async () => {
    reply(rubric('First'));
    reply(rubric('Second', [1, 2]));
    const result = await agent.evaluateWithGeneratedRubric(input.response, input.prompt, criteria);
    expect(result).toMatchObject({ success: false, scores: [], weightedScore: 0 });
    expect(generateText).toHaveBeenCalledTimes(2);
  });
});
