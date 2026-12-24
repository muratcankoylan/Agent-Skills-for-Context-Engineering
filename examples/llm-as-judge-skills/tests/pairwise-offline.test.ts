import { beforeEach, describe, expect, it, vi } from 'vitest';
import {
  executePairwiseCompare,
  PairwiseCompareOutputSchema,
} from '../src/tools/evaluation/pairwise-compare.js';

const generateText = vi.hoisted(() => vi.fn());
vi.mock('ai', () => ({ generateText, tool: (definition: unknown) => definition }));
vi.mock('@ai-sdk/openai', () => ({ openai: () => 'mock' }));

const input = {
  responseA: 'First draft',
  responseB: 'Second draft',
  prompt: 'Write a handoff',
  criteria: ['clarity', 'tone'],
  swapPositions: true,
  allowTie: true,
};

function judgment(winner: string, criteria = input.criteria) {
  return {
    analysis: {
      responseA: { strengths: ['left strength'], weaknesses: [] },
      responseB: { strengths: ['right strength'], weaknesses: [] },
    },
    comparison: criteria.map((criterion) => ({
      criterion,
      winner,
      aAssessment: 'left assessment',
      bAssessment: 'right assessment',
      reasoning: 'Evidence in the displayed order',
    })),
    result: { winner, confidence: 0.8, reasoning: 'Overall evidence' },
  };
}

function queue(...responses: ReturnType<typeof judgment>[]) {
  for (const response of responses) {
    generateText.mockResolvedValueOnce({ text: JSON.stringify(response) });
  }
}

describe('pairwise comparison without a provider', () => {
  beforeEach(() => {
    generateText.mockReset();
  });

  it('preserves both judgments when the judge prefers the first slot twice', async () => {
    queue(judgment('A'), judgment('A'));
    const result = await executePairwiseCompare(input);
    expect(result).toMatchObject({
      success: false,
      status: 'review',
      winner: null,
      confidence: null,
      positionConsistency: { consistent: false, firstPassWinner: 'A', secondPassWinner: 'B' },
    });
    expect(result.passes.map((pass) => pass.order)).toEqual(['AB', 'BA']);
    expect(result.passes[1].analysis.responseA.strengths).toEqual(['right strength']);
    expect(result.passes[1].comparison[0]).toMatchObject({
      winner: 'B',
      aAssessment: 'right assessment',
      bAssessment: 'left assessment',
    });
    expect(PairwiseCompareOutputSchema.parse(result)).toEqual(result);
  });

  it('applies the swap default and matches rows by criterion in the original order', async () => {
    const first = judgment('B');
    first.comparison[0].winner = 'A';
    const second = judgment('A', ['tone', 'clarity']);
    second.comparison[1].winner = 'B';
    queue(first, second);
    const result = await executePairwiseCompare({ ...input, swapPositions: undefined });
    expect(generateText).toHaveBeenCalledTimes(2);
    expect(generateText.mock.calls[1][0].prompt).toContain('## Response A\nSecond draft');
    expect(result).toMatchObject({ success: true, winner: 'B', confidence: 0.8 });
    expect(result.comparison.map((row) => row.winner)).toEqual(['A', 'B']);
    expect(result.passes[1].comparison.map((row) => row.criterion)).toEqual(input.criteria);
    expect(PairwiseCompareOutputSchema.parse(result)).toEqual(result);
  });

  it('requests review if only an individual criterion changes', async () => {
    const second = judgment('B');
    second.comparison[0].winner = 'A';
    queue(judgment('A'), second);
    expect(await executePairwiseCompare(input)).toMatchObject({
      success: false,
      status: 'review',
      winner: null,
      positionConsistency: { consistent: false, disputedCriteria: ['clarity'] },
    });
  });

  it('keeps a genuine tie distinct from a tie paired with a preference', async () => {
    queue(judgment('TIE'), judgment('TIE'), judgment('TIE'), judgment('B'));
    expect(await executePairwiseCompare(input)).toMatchObject({ success: true, winner: 'TIE' });
    expect(await executePairwiseCompare(input)).toMatchObject({ status: 'review', winner: null });
  });

  it('supports one explicitly requested pass without claiming order agreement', async () => {
    queue(judgment('B'));
    const result = await executePairwiseCompare({ ...input, swapPositions: false });
    expect(result).toMatchObject({ success: true, winner: 'B' });
    expect(result.positionConsistency).toBeUndefined();
    expect(generateText).toHaveBeenCalledTimes(1);
  });

  it('rejects incomplete, duplicate or unexpected criteria while retaining the valid pass', async () => {
    for (const criteria of [['clarity'], ['tone', 'tone'], ['tone', 'other']]) {
      queue(judgment('A'), judgment('B', criteria));
      const result = await executePairwiseCompare(input);
      expect(result).toMatchObject({ success: false, status: 'invalid', winner: null });
      expect(result.passes.map((pass) => pass.order)).toEqual(['AB']);
      expect(PairwiseCompareOutputSchema.parse(result)).toEqual(result);
    }
  });

  it('rejects ties when disabled, unexpected verdicts, and out-of-range confidence', async () => {
    const high = judgment('A');
    high.result.confidence = 2;
    const tiedCriterion = judgment('A');
    tiedCriterion.comparison[1].winner = 'TIE';
    for (const pass of [judgment('TIE'), judgment('unknown'), high, tiedCriterion]) {
      queue(pass);
      expect(await executePairwiseCompare({ ...input, allowTie: false })).toMatchObject({
        success: false,
        status: 'invalid',
        winner: null,
        confidence: null,
        passes: [],
      });
    }
  });

  it('does not issue a verdict if the second response is unavailable or malformed', async () => {
    queue(judgment('A'));
    generateText.mockRejectedValueOnce(new Error('Unavailable'));
    queue(judgment('B'));
    generateText.mockResolvedValueOnce({ text: '{' });
    for (const first of ['A', 'B']) {
      const result = await executePairwiseCompare(input);
      expect(result).toMatchObject({
        status: 'invalid',
        winner: null,
        passes: [{ order: 'AB', winner: first }],
      });
    }
  });

  it('rejects ambiguous criteria before asking the judge', async () => {
    expect(await executePairwiseCompare({ ...input, criteria: ['tone', 'tone'] })).toMatchObject({
      success: false,
      status: 'invalid',
      winner: null,
    });
    expect(generateText).not.toHaveBeenCalled();
  });
});
