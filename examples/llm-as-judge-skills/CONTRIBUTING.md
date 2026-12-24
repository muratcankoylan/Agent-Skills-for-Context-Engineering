# Contributing to the judge example

Report the smallest request that exposes a wrong verdict. Include the expected result, the observed status and a synthetic reply that reproduces it. Remove private inputs and credentials.

## Test offline first

From the repository root, use the [offline test instructions](README.md#testing-the-judge). The filtered pairwise and scoring tests use mocked replies. The other test files and examples can make paid provider calls. Keep live runs separate and obtain approval for their scope and budget.

## Change an interface

1. Define the request and result schemas in [src/tools/evaluation](src/tools/evaluation/). Distinguish omitted fields, default values and mandatory inputs for callers bypassing an SDK.
2. Validate model replies before scoring. Define how a caller can identify invalid results, conflicting judgments and missing evidence. Preserve valid passes for review when a later call fails.
3. Export the function and types in the [tool index](src/tools/evaluation/index.ts). Check the [agent wrapper](src/agents/evaluator.ts) and update the [tool documentation](tools/index.md).
4. Add offline tests for a valid answer, a malformed answer and a plausible wrong decision. If names, statuses or missing-value behavior change, explain how callers should migrate.

Use `npm run typecheck` and `npm run build` for the TypeScript implementation. Check documentation examples against the current exports. A mocked test establishes behavior on supplied replies. Changes to preference quality require a separate comparison against independent labels. Follow the [repository contribution guide](../../CONTRIBUTING.md) for review.
