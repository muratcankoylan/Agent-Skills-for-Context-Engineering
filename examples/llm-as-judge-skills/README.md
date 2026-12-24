# LLM-as-a-Judge Skills

> A practical implementation of LLM evaluation skills built using insights from [Eugene Yan's LLM-Evaluators research](https://eugeneyan.com/writing/llm-evaluators/) and the Vercel AI SDK.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.6-blue.svg)](https://www.typescriptlang.org/)

## 🎯 Purpose

This repository demonstrates how to build a TypeScript evaluation prototype as part of the [Agent Skills for Context Engineering](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering) project. It serves as a practical example of:

1. **Skill Development**: How to transform research insights into executable agent skills
2. **Tool Design**: Best practices for building AI tools with proper schemas and error handling
3. **Evaluation Patterns**: Implementation of LLM-as-a-Judge patterns for quality assessment

### Part of the Context Engineering Ecosystem

This project is an example implementation to be added to:
- 📁 [`Agent-Skills-for-Context-Engineering/examples/`](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering/tree/main/examples)

It builds upon the foundational skills from:
- 📚 [`skills/context-fundamentals`](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering/tree/main/skills/context-fundamentals) - Context engineering principles
- 🔧 [`skills/tool-design`](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering/tree/main/skills/tool-design) - Tool design best practices

---

## 📖 Background & Research

### The LLM-as-a-Judge Problem

Evaluating AI-generated content is challenging. Traditional metrics (BLEU, ROUGE) often miss nuances that matter. Eugene Yan's research on [LLM-Evaluators](https://eugeneyan.com/writing/llm-evaluators/) identifies practical patterns for using LLMs to judge LLM outputs.

**Key insights we implemented:**

| Insight | Implementation |
|---------|----------------|
| Direct scoring works best for objective criteria | `directScore` tool with rubric support |
| Pairwise comparison is more reliable for preferences | `pairwiseCompare` tool with position swapping |
| Position bias affects pairwise judgments | Automatic position swapping in comparisons |
| Chain-of-thought improves reliability | All evaluations require justification with evidence |
| Clear rubrics reduce variance | `generateRubric` tool for consistent standards |

### Vercel AI SDK Patterns

The example uses the dependencies declared in [package.json](package.json).

- **Agent Abstraction**: Reusable `EvaluatorAgent` class with multiple capabilities
- **Type-safe Tools**: Zod schemas for all inputs/outputs
- **Structured Output**: JSON responses parsed and validated
- **Error Handling**: Graceful degradation when API calls fail

---

## 🏗️ What We Built

### Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                        LLM-as-a-Judge Skills                         │
├─────────────────────────────────────────────────────────────────────┤
│                                                                       │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────────────────┐  │
│  │   Skills    │    │   Prompts   │    │         Tools           │  │
│  │  (MD docs)  │───▶│  (templates)│───▶│  (TypeScript impl)      │  │
│  └─────────────┘    └─────────────┘    └─────────────────────────┘  │
│         │                                         │                   │
│         │                                         ▼                   │
│         │                              ┌─────────────────────────┐  │
│         └─────────────────────────────▶│    EvaluatorAgent       │  │
│                                         │  ├── score()            │  │
│                                         │  ├── compare()          │  │
│                                         │  ├── generateRubric()   │  │
│                                         │  └── chat()             │  │
│                                         └─────────────────────────┘  │
│                                                     │                 │
│                                                     ▼                 │
│                                         ┌─────────────────────────┐  │
│                                         │   OpenAI GPT-5.2 API     │  │
│                                         └─────────────────────────┘  │
│                                                                       │
└─────────────────────────────────────────────────────────────────────┘
```

### Directory Structure

```
llm-as-judge-skills/
├── skills/                          # Foundational knowledge (MD docs)
│   ├── llm-evaluator/               # LLM-as-a-Judge patterns
│   │   └── llm-evaluator.md         # Evaluation methods, metrics, bias mitigation
│   ├── context-fundamentals/        # Context engineering principles
│   │   └── context-fundamentals.md  # Managing context effectively
│   └── tool-design/                 # Tool design best practices
│       └── tool-design.md           # Schema design, error handling
│
├── prompts/                         # Prompt templates
│   ├── evaluation/
│   │   ├── direct-scoring-prompt.md      # Scoring prompt template
│   │   └── pairwise-comparison-prompt.md # Comparison prompt template
│   ├── research/
│   │   └── research-synthesis-prompt.md
│   └── agent-system/
│       └── orchestrator-prompt.md
│
├── tools/                           # Tool documentation (MD)
│   ├── evaluation/
│   │   ├── direct-score.md          # Direct scoring tool spec
│   │   ├── pairwise-compare.md      # Pairwise comparison spec
│   │   └── generate-rubric.md       # Rubric generation spec
│   ├── research/
│   │   ├── web-search.md
│   │   └── read-url.md
│   └── orchestration/
│       └── delegate-to-agent.md
│
├── agents/                          # Agent documentation (MD)
│   ├── evaluator-agent/
│   │   └── evaluator-agent.md
│   ├── research-agent/
│   │   └── research-agent.md
│   └── orchestrator-agent/
│       └── orchestrator-agent.md
│
├── src/                             # TypeScript implementation
│   ├── tools/evaluation/
│   │   ├── direct-score.ts          # 165 lines - Direct scoring implementation
│   │   ├── pairwise-compare.ts      # Pairwise comparison with review on disagreement
│   │   └── generate-rubric.ts       # 162 lines - Rubric generation
│   ├── agents/
│   │   └── evaluator.ts             # 112 lines - EvaluatorAgent class
│   ├── config/
│   │   └── index.ts                 # Configuration and validation
│   └── index.ts                     # Main exports
│
├── tests/                           # Test suite
│   ├── evaluation.test.ts           # 9 tests for tools
│   ├── skills.test.ts               # 10 tests for skills
│   └── setup.ts                     # Test configuration
│
└── examples/                        # Usage examples
    ├── basic-evaluation.ts
    ├── pairwise-comparison.ts
    ├── generate-rubric.ts
    └── full-evaluation-workflow.ts
```

---

## 🔧 Core Tools Implemented

### 1. Direct Score Tool (`directScore`)

**Purpose**: Evaluate a single response against defined criteria with numerical scores.

**When to Use**:
- Factual accuracy checks
- Instruction following assessment
- Content quality grading
- Compliance verification

**Implementation Highlights**:

```typescript
// From src/tools/evaluation/direct-score.ts

const systemPrompt = `You are an expert evaluator. Assess the response against each criterion.
For each criterion:
1. Find specific evidence in the response
2. Score according to the rubric (1-5 scale)
3. Justify your score
4. Suggest one improvement

Be objective and consistent. Base scores on explicit evidence.`;
```

**Key Features**:
- Weighted criteria support
- Chain-of-thought justification required
- Evidence extraction from response
- Improvement suggestions per criterion
- Configurable rubrics (1-3, 1-5, 1-10 scales)

**Example Usage**:

```typescript
const result = await executeDirectScore({
  response: 'Quantum entanglement is like having two magical coins...',
  prompt: 'Explain quantum entanglement to a high school student',
  criteria: [
    { name: 'Accuracy', description: 'Scientific correctness', weight: 0.4 },
    { name: 'Clarity', description: 'Understandable for audience', weight: 0.3 },
    { name: 'Engagement', description: 'Interesting and memorable', weight: 0.3 }
  ],
  rubric: { scale: '1-5' }
});

// Output:
// {
//   success: true,
//   scores: [
//     { criterion: 'Accuracy', score: 4, justification: '...', evidence: [...] },
//     { criterion: 'Clarity', score: 5, justification: '...', evidence: [...] },
//     { criterion: 'Engagement', score: 4, justification: '...', evidence: [...] }
//   ],
//   overallScore: 4.33,
//   weightedScore: 4.3,
//   summary: { assessment: '...', strengths: [...], weaknesses: [...] }
// }
```

---

### 2. Pairwise Compare Tool (`pairwiseCompare`)

Use [pairwise comparison](tools/evaluation/pairwise-compare.md) when a reviewer must choose between two responses on subjective criteria. By default the tool runs both presentation orders. It maps structured evidence to the original candidate IDs and matches rows by criterion name.

```typescript
const result = await executePairwiseCompare({
  responseA: 'Check the logs.',
  responseB: 'Check receipt E7 before resuming the export.',
  prompt: 'Give the next worker a recovery step.',
  criteria: ['clarity', 'specificity']
});

if (result.success) {
  console.log(result.winner);
} else if (result.status === 'review') {
  console.log(result.positionConsistency);
} else {
  console.error('No valid comparison. Check the request and completed passes.');
}
```

A judge that picks the first slot twice disagrees with itself after remapping. The result now requires **review**. Both passes remain available in `result.passes`. For review or invalid judgments, `winner` and `confidence` are null. A genuine tie requires explicit agreement when both orders are used. Self-reported confidence needs separate calibration.

---

### 3. Generate Rubric Tool (`generateRubric`)

**Purpose**: Create detailed scoring rubrics for consistent evaluation standards.

**When to Use**:
- Establishing evaluation criteria
- Training human evaluators
- Ensuring consistency across evaluations
- Documenting quality standards

**Implementation Highlights**:

```typescript
// Strictness affects the generated rubric:
// - lenient: Lower bar for passing scores
// - balanced: Fair, typical expectations
// - strict: High standards, critical evaluation

const userPrompt = `Create a scoring rubric for:
**Criterion**: ${input.criterionName}
**Description**: ${input.criterionDescription}
**Scale**: ${input.scale}
**Domain**: ${input.domain}

Generate:
1. Clear descriptions for each score level
2. Specific characteristics that define each level
3. Brief example text for each level
4. General scoring guidelines
5. Edge cases with guidance`;
```

**Key Features**:
- Domain-specific terminology
- Configurable strictness levels
- Example generation for each level
- Edge case guidance
- Scoring guidelines

**Example Usage**:

```typescript
const result = await executeGenerateRubric({
  criterionName: 'Code Readability',
  criterionDescription: 'How easy the code is to understand and maintain',
  scale: '1-5',
  domain: 'software engineering',
  includeExamples: true,
  strictness: 'balanced'
});

// Output:
// {
//   success: true,
//   levels: [
//     { score: 1, label: 'Poor', description: '...', characteristics: [...], example: '...' },
//     { score: 2, label: 'Below Average', ... },
//     { score: 3, label: 'Average', ... },
//     { score: 4, label: 'Good', ... },
//     { score: 5, label: 'Excellent', ... }
//   ],
//   scoringGuidelines: [...],
//   edgeCases: [{ situation: '...', guidance: '...' }]
// }
```

---

### 4. Evaluator Agent

**Purpose**: High-level agent that combines all evaluation tools with conversational capability.

**Implementation**:

```typescript
export class EvaluatorAgent {
  private model: string;
  private temperature: number;

  constructor(config?: EvaluatorAgentConfig) {
    this.model = config?.model || 'gpt-5.2';
    this.temperature = config?.temperature || 0.3;
  }

  // Score a response
  async score(input: DirectScoreInput) { ... }

  // Compare two responses
  async compare(input: PairwiseCompareInput) { ... }

  // Generate a rubric
  async generateRubric(input: GenerateRubricInput) { ... }

  // Full workflow: generate rubric then score
  async evaluateWithGeneratedRubric(response, prompt, criteria) { ... }

  // Chat-based evaluation
  async chat(userMessage: string) { ... }
}
```

---

## Testing the judge

Run the [offline pairwise tests](tests/pairwise-offline.test.ts) with the command below. They use synthetic judgments to check mapping, criterion disagreement, ties and invalid results. The other test files call a model and can incur charges.

```sh
npm test -- tests/pairwise-offline.test.ts --retry=0
```

Historical live runs used a different implementation. Validate preference quality separately against independent labels and check false approvals on the target workload. An order check can identify disagreement without establishing which judgment was correct.

---

## 🚀 Quick Start

### Installation

```bash
cd examples/llm-as-judge-skills
npm install
```

### Configuration

Create a `.env` file:

```bash
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-5.2  
```

### Basic Usage

```typescript
import { EvaluatorAgent } from './src/agents/evaluator';

const agent = new EvaluatorAgent();

// Score a response
const scoreResult = await agent.score({
  response: 'Your AI-generated response',
  prompt: 'The original prompt',
  criteria: [
    { name: 'Accuracy', description: 'Factual correctness', weight: 1 }
  ]
});

console.log(`Score: ${scoreResult.overallScore}/5`);

// Compare two responses
const compareResult = await agent.compare({
  responseA: 'First response',
  responseB: 'Second response',
  prompt: 'The prompt',
  criteria: ['quality', 'completeness'],
  allowTie: true,
  swapPositions: true
});

console.log(compareResult.success ? compareResult.winner : compareResult.status);
```

---

## 🔗 Integration with Agent Skills Repository

This project is designed to be added to the examples section of the main repository:

```
Agent-Skills-for-Context-Engineering/
├── skills/
│   ├── context-fundamentals/     # Foundation (referenced by this project)
│   └── tool-design/              # Foundation (referenced by this project)
├── examples/
│   └── llm-as-judge-skills/      # ← This project
│       ├── README.md
│       ├── skills/
│       ├── tools/
│       ├── agents/
│       └── src/
```

### How This Example Demonstrates the Framework

1. **Skills → Prompts → Tools**: Shows the progression from knowledge (MD files) to executable code
2. **Context Engineering**: Applies context fundamentals in evaluation prompts
3. **Tool Design Patterns**: Implements Zod schemas, error handling, and clear interfaces
4. **Agent Architecture**: Uses AI SDK patterns for agent abstraction

---

## 📋 API Reference

### DirectScoreInput

```typescript
interface DirectScoreInput {
  response: string;              // The response to evaluate
  prompt: string;                // Original prompt
  context?: string;              // Additional context
  criteria: Array<{
    name: string;                // Criterion name
    description: string;         // What it measures
    weight: number;              // Relative importance (0-1)
  }>;
  rubric?: {
    scale: '1-3' | '1-5' | '1-10';
    levelDescriptions?: Record<string, string>;
  };
}
```

### PairwiseCompareInput

```typescript
interface PairwiseCompareInput {
  responseA: string;             // First response
  responseB: string;             // Second response
  prompt: string;                // Original prompt
  context?: string;              // Additional context
  criteria: string[];            // Comparison aspects
  allowTie?: boolean;            // Allow tie verdict (default: true)
  swapPositions?: boolean;       // Mitigate position bias (default: true)
}
```

### GenerateRubricInput

```typescript
interface GenerateRubricInput {
  criterionName: string;         // Name of criterion
  criterionDescription: string;  // What it measures
  scale?: '1-3' | '1-5' | '1-10';
  domain?: string;               // Domain for terminology
  includeExamples?: boolean;     // Generate examples
  strictness?: 'lenient' | 'balanced' | 'strict';
}
```

---

## 🛠️ Development

### Scripts

```bash
npm run build       # Compile TypeScript
npm run dev         # Watch mode
npm test            # Includes live provider calls
npm run lint        # ESLint
npm run format      # Prettier
npm run typecheck   # Type check
```

### Adding New Tools

1. Create `src/tools/<category>/<tool-name>.ts`
2. Define input/output Zod schemas
3. Implement execute function
4. Export from `src/tools/<category>/index.ts`
5. Add documentation in `tools/<category>/<tool-name>.md`
6. Write tests

---

## 📄 License

MIT License - see [LICENSE](LICENSE) for details.

---

## 🙏 Acknowledgments

- [Eugene Yan](https://eugeneyan.com/writing/llm-evaluators/) - LLM-as-a-Judge research
- [Vercel AI SDK](https://sdk.vercel.ai/) - Agent patterns and tooling
- [Agent Skills for Context Engineering](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering) - Foundation framework
