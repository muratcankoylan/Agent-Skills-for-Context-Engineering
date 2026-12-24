# Compare context policies

## Bound the next request

Use one consistent unit and the actual serialized form. For a shared window, let `B` be the smaller of the input cap and the shared limit minus the completion reserve. For separate limits use the input cap and check the completion against its own cap.

```text
room_for_payload = B - input_before_result - result_wrapper - uncertainty_reserve
```

If the result already appears in the counted input, account only for the additional material. If the request is too large even with an empty result, shrink earlier eligible state or stop. A summary operation can itself overflow. Measure the summarizer's input separately.

For a hypothetical request with a shared limit of 12,000, an output reserve of 2,000 and 9,400 already occupied by serialized input, wrappers and uncertainty, only 600 remain. A 900-unit result needs a smaller page, a reference or an earlier reduction. Prefix reuse cannot change this arithmetic.

## Test reversible masking

Use a resolved tool call with an independent check on the stored content. The local example in `scripts/compaction.py` reads a listing containing `module A=3.1` and `module B=4.0`. It retains the first finding and returns these fields.

```json
{
  "call_id": "build-27",
  "status": "ok",
  "finding": "module A=3.1",
  "source": "build-27/deps@r7",
  "omitted": "full tool payload"
}
```

Keep any transport-level tool result envelope intact. Store the full payload first, read it back as the intended consumer, verify its version, and publish the replacement only if both storage and retrieval succeed. On a stale, expired or unauthorized reference, preserve the active copy if permitted. Otherwise report the evidence gap. Never route around the access check.

Also test a repeated read, a changed source and a worker with no access. The first should recover the original material. The second must resolve to the recorded version or report it as unavailable. The last should reveal no protected payload.

## Account for the first changed token

Consider a hypothetical runtime that reuses the exact common prefix, with no rounding, eviction or additional reuse. The entire prior 9,200-token input is warm. The next request appends 200 tokens including wrappers. Both options fit. Replacing a 1,200-token observation with a 200-token reference changes the first token after a 2,000-token prefix.

| Next request | Total input | Reused input | Input to process anew |
| --- | ---: | ---: | ---: |
| Append only | 9,400 | 9,200 | 200 |
| Replace and append | 8,400 | 2,000 | 6,400 |
| Same replacement with a cold cache | 8,400 | 0 | 8,400 |

The edit frees 1,000 tokens but adds 6,200 tokens of fresh work on that warm turn. With a cold cache in both arms, it saves 1,000 tokens of fresh work. If a hard cap rules out the unedited request, compare against another feasible strategy such as a narrower next result. Include any prefix rebuilt by that alternative.

To check the estimate, record the first changed serialized token, measured cache reads and writes, and fresh input by request. Compare the same workload with the edit deferred until a phase boundary. If several edits are inevitable, try one rewrite against separate rewrites that repeatedly invalidate the same suffix. Never freeze user corrections, permissions or time-sensitive facts to protect a prefix.

### Put a price on the warm turn

Let `u` be the unit price of fresh input and `c` the unit price of a cache read. Assume these are the only costs that change. Using the two warm rows above, the replacement changes input spend by

```text
(6,400 - 200) × u + (2,000 - 9,200) × c = 6,200u - 7,200c
```

For an illustrative tariff of five units per fresh token and one per cached token, the warm append costs 10,200 units. Replacing costs 34,000. If subsequent requests fully reuse either prefix and append the same material, the shorter prefix then saves 1,000 units per request. It takes 24 such requests to recover the initial difference. A cache eviction, archive read or different continuation changes this calculation. Check the observed remaining run length before accepting that trade.

## Price a split before dispatch

Suppose two source trees each need a compatibility review against one contract. Compare a sequential review with two workers on the same snapshot.

1. Count the contract and tools in **each** worker request. For each step include the expected file reads, history, report and reply reserve. A worker that still cannot fit its own task needs smaller reads or a different split.
2. Define the handoff before starting. Each worker returns the contract revision, affected callers, evidence ranges, failing inputs and unknowns. Reserve enough room in the coordinator for both reports, conflicting evidence and the final response.
3. Include a change in which a producer on one side emits a value the consumer on the other rejects. Individually passing tests can hide the incompatibility. Assign the cross-tree check to the coordinator and verify both revisions before accepting a clean result.
4. Withhold one worker report. Mark the corresponding coverage missing, account for any retry and report the remaining conclusions at their actual scope. If verification requires replaying both entire investigations, try partitioning by end-to-end feature instead.

## Separate savings from redistribution

| Question | Record per task and condition |
| --- | --- |
| Did it fit? | Largest rendered request, overflow and fallback counts |
| Did it work? | End state, required artifacts and critical failures |
| Did it cost less? | Input, cached reads, cache writes, generated output, retrieval, retries, workers and tool fees |
| Was it faster? | End-to-end elapsed time and critical-path dependencies |

If cached reads are included in total input, subtract them before pricing uncached input. Follow the billing categories of the actual provider. Where cost is unavailable, report token volumes by category and leave monetary savings unknown. For parallel workers sum consumption across workers, measure the elapsed task time directly and include coordinator work.

Compare matched tasks with a fixed model, prompt policy, tools and grader. For a cache experiment, vary only the dynamic fields under study and log reuse when cold and warm. For retrieval scope, include a question requiring an exception outside the obvious section. For partitioning, include one case requiring evidence from more than one worker.

Report completed and failed tasks separately, plus total spend across all attempts divided by successful completions. With no successes this ratio is undefined. Keep the original policy available until the candidate passes the required quality checks.
