---
name: context-optimization
description: "Reduce token cost, latency or peak context size in an agent trace. Compare masking tool outputs, narrowing retrieval, reusing cached prefixes and partitioning work across subagents."
---

# Separate context overflow from cost and latency

Measure one end-to-end task, including retries and delegated calls. Find the largest serialized request and separate the repeated input from the new material at each step. A cache hit can reduce prefill work while leaving exactly the same room for the next tool result.

## Will the next result fit?

Count tokens in the deployed message format. Check the requested completion against its own cap. For a shared window, calculate

```text
input_cap = min(input_limit, shared_limit - reserved_completion)
payload_room = input_cap - occupied_input - result_wrapper - uncertainty_reserve
```

With independent windows, use the input limit directly. Count the new result and its wrapper once. Negative room means even the empty response envelope would overflow.

Suppose the shared limit and input cap are both 12,000. Reserve 2,000 for output, 50 for the wrapper and 150 for estimation error. With 9,200 already in use, a 900-token result exceeds the remaining budget by 300 tokens. Ask for a smaller page with a cursor. If the result must be read as a unit, free at least 300 tokens elsewhere and recount the serialized request. The [offline calculator](scripts/compaction.py) reproduces these figures.

## Mask a resolved result

Measure how often large tool responses reappear across turns. In a [materials science workflow](https://arxiv.org/abs/2511.22729), the authors tested pointers when raw results could overflow the context. A pointer is useful only while the next reader can recover the intended bytes.

For a completed dependency listing, keep the call ID, status, exact package version under investigation and a versioned locator. Keep the current failing stack trace visible. Save the listing first, read it as the intended consumer and compare it with the original. The calculator's `preview_mask` performs this equality check for successful calls. The caller verifies the finding and retention period. Preserve the tool envelope and distinct operation IDs.

Force a follow-up about a second package absent from the preview. If retrieval fails or returns a newer listing, retain the original where permitted or report the evidence gap. Include the reread in the cost comparison.

## Test one change against the existing policy

For a cache investigation, compare the serialized requests up to the first difference. Inspect tool order, generated IDs and timestamps before moving any messages. [OpenAI describes](https://openai.com/index/gpt-5-6-frontier-intelligence-efficiency/) keeping stable tool definitions and applying mutable settings at execution. Replay one permission change against a warm cache. A previously allowed operation must still be denied after revocation.

- **Repeated cache misses.** Move volatile fields after the stable prefix where instruction priority permits. Compare cold and warm requests and inspect reused tokens after the first edit.
- **Irrelevant documents.** Scope retrieval to the active revision. Include a case whose answer depends on an exception in a neighboring section.
- **Independent subtasks.** Compare isolated workers against one agent, charging for coordinator input, duplicate reads and the final merge.

Use the [comparison worksheet](references/optimization_techniques.md) to report completion, critical errors, peak input, elapsed time and total spend per success. Include failed attempts in spend. With zero successes, report total spend and leave cost per success undefined. Leave cost unknown when only token counts are available. Revert any change that loses required evidence or breaks a critical check.
