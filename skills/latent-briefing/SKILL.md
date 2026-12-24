---
name: latent-briefing
description: "Evaluate KV cache compaction when workers replay an orchestrator's trajectory. Design or test an Attention Matching handoff on a runtime that exposes the cache."
---

# Evaluate a KV cache handoff between agents

Trace one worker call from assignment through answer verification. Measure how much time and memory go to replaying the orchestrator's history. First try the simplest way to supply the missing evidence.

| Observation | Comparison to run |
| --- | --- |
| Calls repeat an identical prefix. | Reuse the unchanged prefix and measure actual cache hits. |
| The worker needs a known document or prior decision. | Retrieve the record by ID or pass a short brief with source pointers. |
| Each worker needs different, unpredictable parts of a growing history. | Compare task-specific cache compaction with full replay and the best text path. |

Check whether the serving runtime can inspect, modify and reinstall worker key and value tensors. If any step is unavailable, report the limitation and use an authorized text path. If the handoff must be independently auditable, retain the underlying records and a way to inspect them.

## Build the cache in the worker model

Filter the history to records this worker can read **before** prefill. Later tokens can encode information from earlier restricted spans. Deleting positions after prefill cannot enforce isolation.

Encode the allowed history with the worker's model and tokenizer. Bind cache reuse to authorization scope, source revisions, weights, prompt format, position scheme and attention layout. Invalidate affected caches when inputs or permissions change. Keep trusted instructions and the exact assignment outside the compressed history.

Build each worker's view from an unmodified authorized source. If worker A discards a footnote, worker B cannot recover it by appending a new question to A's compressed state. Include approved updates when building B's view and account for retaining a full cache or repeating prefill.

1. Run an [unchanged cache round trip](references/attention-matching-formulation.md#check-the-runtime-before-a-quality-trial). Resolve any unexplained differences in next-token scores before tuning.
2. Derive queries from the assignment. For the shared mask in [Ramp's experiment](https://labs.ramp.com/research/latent-briefing-kv-cache/), take root mean square attention over task queries for each position and head, then sum uniformly across layers and heads. Keep positions strictly above the median score plus a tuned multiple of the median absolute deviation.
3. Fit the [Attention Matching bias and value corrections](references/attention-matching-formulation.md) on those positions. Check that the serving kernel applies them and respects original positions. Include deletion alone as a separate baseline.
4. Fall back to full authorized prefill or retrieval for unsupported kernels, flat scores, empty masks or excess memory use. Test [the empty-mask case](references/attention-matching-formulation.md#thresholding-vs-fixed-top-k) before an expensive evaluation.

## Measure the whole handoff

Give two workers the same document. Ask one for the raw total of a table and the other for the total after applying an exclusion in a footnote. Require the second worker to identify the excluded row. Compare separate masks, then swap them. Score the total, exception and source pointer separately. A correct total can conceal a lost exception.

Tune on development tasks. Freeze the settings before testing fresh questions. Compare identical requests first, then let the orchestrator choose its own delegations. Include construction, transfer, peak memory, generation, retries and source rereads. Separate cold starts from repeated calls.

[Ramp Labs](https://labs.ramp.com/research/latent-briefing-kv-cache/) reports lower median worker and total token use at selected thresholds across three LongBench v2 conditions. Its optimized runtime still spent about 1.7 seconds at the median on compaction. Measure the entire task on the target hardware. Return the cost and quality trade-off by task, evidence failures, fallback frequency and the cheapest path meeting the acceptance criteria. Keep text available for verification.
