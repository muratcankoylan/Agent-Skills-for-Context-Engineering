import { openai } from '@ai-sdk/openai';
import { generateText } from 'ai';
import { config } from '../config/index.js';
import { DirectScoreInputSchema, scoreFailure } from '../tools/evaluation/direct-score.js';
import { 
  executeDirectScore, 
  executePairwiseCompare, 
  executeGenerateRubric,
  type DirectScoreInput,
  type PairwiseCompareInput,
  type GenerateRubricInput
} from '../tools/evaluation/index.js';

export interface EvaluatorAgentConfig {
  model?: string;
  temperature?: number;
  maxTokens?: number;
}

export class EvaluatorAgent {
  private model: string;
  private temperature: number;

  constructor(agentConfig?: EvaluatorAgentConfig) {
    this.model = agentConfig?.model || config.openai.model;
    this.temperature = agentConfig?.temperature || 0.3;
  }

  /**
   * Score a response against defined criteria
   */
  async score(input: DirectScoreInput) {
    return executeDirectScore(input);
  }

  /**
   * Compare two responses and pick the better one
   */
  async compare(input: PairwiseCompareInput) {
    return executePairwiseCompare(input);
  }

  /**
   * Generate a rubric for a criterion
   */
  async generateRubric(input: GenerateRubricInput) {
    return executeGenerateRubric(input);
  }

  /**
   * Full evaluation workflow: generate rubric, then score
   */
  async evaluateWithGeneratedRubric(
    response: string,
    prompt: string,
    criteria: Array<{ name: string; description: string; weight?: number }>
  ) {
    const started = Date.now();
    const checked = DirectScoreInputSchema.safeParse({ response, prompt, criteria });
    if (!checked.success) {
      return scoreFailure(started, Array.isArray(criteria) ? criteria.length : 0, 'Invalid request');
    }
    const requested = checked.data.criteria;
    const rubrics = await Promise.all(
      requested.map(c => this.generateRubric({
        criterionName: c.name,
        criterionDescription: c.description,
        scale: '1-5',
        includeExamples: false,
        strictness: 'balanced'
      }))
    );
    if (rubrics.some(r => !r.success)) {
      return scoreFailure(started, requested.length, 'Incomplete generated rubric');
    }

    // A shared level map would incorrectly apply one criterion's anchors to all the others.
    return this.score({
      response,
      prompt,
      criteria: requested.map((criterion, i) => ({
        ...criterion,
        description: [criterion.description, ...rubrics[i].levels.map(
          level => `  ${level.score}: ${level.label} - ${level.description}`
        )].join('\n')
      })),
      rubric: { scale: '1-5' }
    });
  }

  /**
   * Chat-based evaluation for custom queries
   */
  async chat(userMessage: string) {
    const result = await generateText({
      model: openai(this.model),
      system: `You are an expert evaluator of AI-generated content.
Your role is to assess quality, identify issues, and provide actionable feedback.
Be objective, specific, and constructive in your evaluations.`,
      prompt: userMessage,
      temperature: this.temperature
    });

    return {
      text: result.text,
      usage: result.usage
    };
  }
}

// Default instance
export const evaluatorAgent = new EvaluatorAgent();

