# Judge a pair of responses

A judge can prefer the first answer twice, even when the answers trade places. The [pairwise comparison](tools/evaluation/pairwise-compare.md) runs both orders by default, maps each judgment back to the original response IDs and sends conflicting verdicts for review. A tie means the judge explicitly considered the answers equivalent.

Use this example for judgments such as clarity or specificity. Check facts, permissions and actual side effects independently. An answer can be clear and still describe a delivery that never happened.

## Testing the judge

From the repository root, install the example dependencies and run the offline checks.

```sh
cd examples/llm-as-judge-skills
npm install --ignore-scripts --no-package-lock
npm run typecheck
npm test -- tests/pairwise-offline.test.ts tests/scoring-offline.test.ts --retry=0
```

The [pairwise tests](tests/pairwise-offline.test.ts) and [scoring tests](tests/scoring-offline.test.ts) supply synthetic model replies. Inspect the case where both passes pick the same winner but disagree on one criterion. The tool returns `review`. A caller checking only the overall winner would miss that disagreement.

The unfiltered test suite and scripts in `examples/` call a provider and can incur charges. The offline tests check result handling. To estimate preference quality, use independent human judgments on held-out examples and count false approvals, unresolved cases and invalid judgments separately.

## Read a comparison

The following TypeScript example uses the exports from [src/index.ts](src/index.ts). It makes live requests. Use authorized data and configure provider access before running it.

```typescript
import { executePairwiseCompare } from './src/index.js';

const result = await executePairwiseCompare({
  prompt: 'Give the next worker a recovery step.',
  responseA: 'Check the logs.',
  responseB: 'Check receipt E7 before resuming the export.',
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

### Migration from the earlier pairwise judge

| Status | What a caller can use |
| --- | --- |
| `judged` | Read `winner` as A, B or TIE. If order swapping was disabled, only one judgment exists. |
| `review` | Inspect `positionConsistency.disputedCriteria` and both entries in `passes`. The two valid judgments disagree on the winner or a criterion. |
| `invalid` | Check the input and previously completed passes. A failed second call can leave a usable first pass, with no final verdict. |

For both unresolved outcomes, `success` is false and `winner`, `confidence` and `analysis` are null. Earlier callers that treated disagreement as a tie must handle these statuses before reading any winner. Self-reported confidence requires calibration. The [mapping table](tools/evaluation/pairwise-compare.md#reconcile-display-order) covers swapped slots, missing criteria and ties.

## Score a response or draft a rubric

The [evaluator](agents/evaluator-agent/evaluator-agent.md) also exposes two single-response tools. Both tools validate the request before making a provider call and check returned rows against the requested criteria or scale. Check `success` and inspect the evidence before using the result. A structurally valid judgment can still be wrong.

| Task | Inputs and checks |
| --- | --- |
| [Score a response](tools/evaluation/direct-score.md) | Use distinct names and at least one positive weight. A zero-weight criterion still receives a score but contributes nothing to the weighted mean. A failure returns placeholder zeros. |
| [Generate a rubric](tools/evaluation/generate-rubric.md) | Supply the criterion and its definition. The defaults are five levels, examples enabled and balanced strictness. Inspect adjacent levels against borderline cases. |

### Migrating an existing scorer

If a provider returns missing, duplicate, unknown or out-of-range scores, the whole judgment now fails. Results follow the requested criterion order. The generated-rubric workflow formerly shared the first criterion's descriptions across the batch. It now supplies each criterion with its own levels and skips scoring if any required rubric fails. Re-evaluate both candidates under the new rules before comparing their scores.

## Run a live example

The [configuration](src/config/index.ts) reads `OPENAI_API_KEY` and optional `OPENAI_MODEL` from the environment. Keep secrets out of the repository. Choose one command after reviewing its input, number of calls and spending limit.

| Script | Operation |
| --- | --- |
| [Basic evaluation](examples/basic-evaluation.ts) | `npm run example:basic` |
| [Compare two answers](examples/pairwise-comparison.ts) | `npm run example:compare` |
| [Create scoring levels](examples/generate-rubric.ts) | `npm run example:rubric` |
| [Combine generation and scoring](examples/full-evaluation-workflow.ts) | `npm run example:full` |

## Where to make a change

The [tool index](tools/index.md) links the implementations, exported schemas and result contracts. The [agent index](agents/index.md) distinguishes the evaluator from design sketches for larger workflows. The [prompt templates](prompts/index.md) are reading material. Changing a Markdown file leaves the prompts embedded in the TypeScript functions unchanged.

Use [evaluation](../../skills/evaluation/SKILL.md) to establish objective outcomes and [advanced evaluation](../../skills/advanced-evaluation/SKILL.md) to calibrate subjective judgments. The [design notes](skills/index.md) draw on [Eugene Yan's review](https://eugeneyan.com/writing/llm-evaluators/) and the [Vercel AI SDK](https://sdk.vercel.ai/). See the [contributor guide](CONTRIBUTING.md) and [MIT license](LICENSE).
