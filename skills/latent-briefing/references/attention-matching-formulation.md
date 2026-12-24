# Check a task-specific Attention Matching cache

Use the [Attention Matching paper](https://arxiv.org/abs/2602.16284) for the underlying optimization and [Ramp's description](https://labs.ramp.com/research/latent-briefing-kv-cache/) for the worker handoff. Keep the task selection rule separate from how a retained cache is fitted.

## AM Compaction Objective

Given a full KV cache of size `S`, Attention Matching seeks a smaller cache of size `t < S` whose attention outputs stay close to the original. For a single head, write the objective schematically with the usual attention scale absorbed into the queries. Compare the same allowed positions under the runtime's masking and position conventions.

```text
softmax(Q * C1^T + beta) * C2 ~= softmax(Q * K^T) * V
```

Here `C1` holds the selected keys. The additive bias `beta` adjusts their relative weight and the reconstructed values `C2` approximate the original output. Assess the result with continuation queries outside the fit. A small residual on the fitting queries alone can hide poor generalization.

The original AM procedure selects positions, solves for `beta` and reconstructs `C2` independently for each layer and head.

Different heads can retain different positions. A runtime that expects a common layout must handle those index sets explicitly.

## What Latent Briefing Changes

Three choices affect the experiment.

1. **Query source changes.** Standard AM may score keys using queries sampled from the context itself. Latent Briefing instead uses queries derived from the **current worker task prompt**.
2. **Scoring becomes task-conditioned.** Run the trajectory through the worker model and score each history key with attention from the task queries.
3. **Selection becomes shared.** Scores are aggregated across layers and heads into one per-position score so the system can use a single keep/drop mask.

```text
trajectory -> K, V
task prompt -> Q_task
score(position) = aggregate_attn(Q_task, K[position])
keep if score(position) exceeds threshold
```

## Why the Shared Mask Matters

Per-head selection allows a specialist head to keep positions that other heads ignore. It also requires managing different index sets. A shared mask gives the heads one retained sequence layout. Measure whether batching saves time on the actual runtime and whether a rare but decisive token disappears under aggregation.

## Thresholding vs Fixed Top-k

A top-k policy sets the number of retained positions in advance. The following rule lets that number change with the assignment.

```text
keep position i if score[i] > median(score) + k * MAD(score)
```

Here `MAD` is the median absolute deviation from the median, without a scaling factor. For a fixed score vector, increasing `k` can only preserve or shrink the retained set. Different tasks can retain very different fractions at the same `k`.

For a synthetic selection test, take scores `[1, 2, 3, 4, 9]`. The median is 3. Absolute deviations are `[2, 1, 0, 1, 6]`, so MAD is 1. With `k = 0`, retain the positions scored 4 and 9. With `k = 1`, the strict comparison drops the position scored 4. If it held the row exclusion, the new cache is smaller and the task answer may be wrong. With `k = 6`, no position survives. Test the fallback explicitly. A zero MAD makes this particular sweep insensitive to `k`, even if there are a few outliers.

## Check the runtime before a quality trial

1. **No compaction.** Run a worker normally and after exporting and reinstalling its unchanged cache. Compare next-token scores on the same continuation within a tolerance established by repeated unchanged runs. If these disagree, inspect cache layout, precision, attention masks and position offsets first.
2. **Retain every position.** Set the bias adjustment to zero and use the original values. Compare again. A difference here points to the serving path, even when the answer text happens to match.
3. **Fix the retained positions.** Compare simple deletion with corrected bias and reconstructed values. Preserve original position handling for retained keys and subsequent queries. Ensure the task prompt used for scoring appears exactly once in the generation input. Inspect a case with nonzero corrections to detect a kernel that ignores them.
4. **Vary only the task.** Start from identical evidence and compare the two task masks. Swap their assignments. Include a short exception, a distant dependency and an irrelevant passage. Verify the answer against the original records and record any source rereads.

## Check the cost of retaining the full history

For a dense cache with uniform layers, estimate the stored bytes for one unpadded sequence as

```text
2 × layers × stored positions × KV heads × head dimension × bytes per element
```

Count key and value heads actually stored. Multiple query heads can share a KV head. For a synthetic 32-layer cache with 8 KV heads, dimension 128 and 2-byte elements, each position costs 131,072 bytes. An 8,192-position history uses 1 GiB. A private 2,048-position copy adds 256 MiB if the original stays resident. Four such copies plus the original occupy 2 GiB before offsets, bias corrections, allocator padding or temporary workspace. Compare against a runtime that can share an exact uncompressed prefix across workers.

Inspect actual allocation and release events. A masked view that pins the original pages can reduce attention work while freeing no memory. Count bytes transferred separately from bytes retained.

## Separate a repeatable effect from a change in delegation

First replay fixed worker requests and authorized histories under each method. Compare errors by task, retained positions, compacted bytes and time through the final answer. Then let the orchestrator choose its own worker calls across repeated trials. Count extra calls, retries and failures. If a run asks fewer questions, report that change separately from the per-call savings.

Account for shared work once. A warm base cache consumes memory even when workers see small views. A copied cache may also use transfer buffers and temporary solver storage. Measure peak usage with concurrent calls and distinguish the sum of compute time from elapsed wall time. If the worker runtime can serve only the full cache and text, retain those as the actual deployment options.
