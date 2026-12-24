---
name: context-optimization
description: "Reduce token cost, latency or peak context size in an agent trace. Compare masking tool outputs, narrowing retrieval, reusing cached prefixes and partitioning work across subagents."
---

# Find the cost of carrying context

Identify the binding constraint for one end-to-end task. For overflow, inspect the largest request. For spend, count every request, including retries and delegated calls. For latency, trace the operations that delay completion. A warm cache can reduce prefill work while leaving exactly the same room for the next tool result.

## Will the next result fit?

Count tokens in the deployed message format. Check the requested completion against its own cap. For a shared window, calculate

```text
input_cap = min(input_limit, shared_limit - reserved_completion)
payload_room = input_cap - occupied_input - result_wrapper - uncertainty_reserve
```

With independent windows, use the input limit directly. Count each result and wrapper once. A negative balance means even an empty result would exceed the planned budget. Reduce earlier material before making another call.

Suppose the shared and input limits are both 12,000. Reserving 2,000 for output leaves 10,000 for input. With 9,200 already occupied, a 50-token wrapper and a 150-token uncertainty allowance, the payload has 600 tokens available. Request a smaller page with a cursor. If a 900-token result must be read whole, free at least 300 tokens elsewhere and recount the final request. Run `python3 scripts/compaction.py` to reproduce the [calculation](scripts/compaction.py).

## Choose the first intervention

Break down the trace by instructions, tool definitions, retrieved passages, history and tool results. Attribute each block once per request. A single large result can overflow the window. A smaller schema repeated on every turn may dominate total input.

| Trace evidence | First change to test | Failure to look for |
| --- | --- | --- |
| Retrieved passages span unrelated revisions | Select the applicable scope before ranking. | A governing exception in a neighboring section disappeared. |
| A completed listing travels through many turns | Narrow the tool response or mask the resolved payload. | A follow-up needs an omitted detail. |
| A long investigation crowds out the patch | Checkpoint the completed phase and retain recent exchanges. | A correction or unresolved effect is lost. |
| Cache misses start early | Compare tool order, generated IDs and timestamps at the first differing token. | A rewrite changes authority or stale settings survive. |
| Independent investigations compete for space | [Budget each worker and the merge](references/optimization_techniques.md#price-a-split-before-dispatch). | Neither worker checks an incompatibility across the two results. |

## Mask a resolved result

In a [materials science workflow](https://arxiv.org/abs/2511.22729), the authors tested pointers when raw tool results could exhaust the context. Start by measuring how much of your own trace comes from repeated tool payloads.

For a completed dependency listing, keep the tool envelope, call ID, status, exact package version under investigation and a versioned locator. Leave the active failure trace visible. Save the listing first and verify it as the intended consumer. The calculator's `preview_mask` compares the recovered record with the original for successful calls. The caller verifies the finding, retention period and final fit.

Ask about another package omitted from the preview. If the read fails or returns a newer listing, keep the original where permitted or report the evidence gap. Include the reread in spend.

## Test one change against the existing policy

[Compare a warm append with an early replacement](references/optimization_techniques.md#account-for-the-first-changed-token). The smaller request can require much more prefill. Move volatile fields after a stable prefix only where instruction priority permits. [OpenAI describes](https://openai.com/index/gpt-5-6-frontier-intelligence-efficiency/) ordering tool definitions deterministically and applying mutable settings at execution. Replay a permission revocation with a warm cache and verify that the operation is denied.

Compare one change at a time on [matched tasks](references/optimization_techniques.md). Report completion, critical errors, peak input, elapsed time and total spend per success. Count failed attempts, summarization, duplicate reads and coordination. With zero successes, leave the ratio undefined. With token counts alone, leave monetary cost unknown. Revert a change that loses required evidence or breaks a critical check.
