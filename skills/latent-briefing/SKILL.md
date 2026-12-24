---
name: latent-briefing
description: "Evaluate KV cache compaction when workers replay an orchestrator's trajectory. Design or test an Attention Matching handoff on a runtime that exposes the cache."
---

# Test a KV cache handoff between agents

Measure how much of each worker call goes to processing repeated history. Benchmark ordinary prefix caching, a short text brief and retrieval by source ID first. If the runtime cannot read and install worker KV state, use the best authorized text path.

## Build the cache in the worker model

Filter the trajectory to the records this worker may read **before** prefill. Information from a restricted span can already be present in the representations of later tokens. Removing the span afterward cannot enforce isolation.

Encode the allowed history with the worker's model and tokenizer. Bind the resulting cache to its access scope, source revision, model weights, prompt format, position scheme and attention layout. Invalidate on permission changes. Keep trusted instructions and the exact assignment outside the compressed history.

For each assignment, derive query vectors from its task prompt and score the trajectory keys against them. To reproduce the shared mask in [Ramp's experiment](https://labs.ramp.com/research/latent-briefing-kv-cache/), take the root mean square attention over task queries for each position and head. Sum across layers and heads with uniform weights. Retain positions above the median score plus a tuned multiple of the median absolute deviation.

Apply the [Attention Matching bias and value corrections](references/attention-matching-formulation.md) under that mask. Dropping keys alone gives a different baseline. Check that the serving kernel applies the corrections and preserves position handling. Fall back to full authorized prefill or retrieval on unsupported kernels, flat scores, an empty mask or excess memory use.

## Measure the whole handoff

Give two workers the same document. Ask one for a table total and the other whether a footnote excludes a row. Compare full prefill, the best text path and a separate mask for each task. Swap masks as a control. Score the total, exception and source pointer separately. A correct total can conceal a lost exception.

Tune retention on development tasks and freeze it before comparing fresh questions. Include cache construction, transfer, peak memory, generation, retries and source rereads. Measure cold starts and repeated calls separately.

[Ramp Labs](https://labs.ramp.com/research/latent-briefing-kv-cache/) reports lower worker and total token use at selected thresholds on long-document questions. Their runtime also pays for compaction. Adopt the handoff only if the measured end-to-end gain justifies the added machinery and critical evidence survives. Keep the text path available for verification.
