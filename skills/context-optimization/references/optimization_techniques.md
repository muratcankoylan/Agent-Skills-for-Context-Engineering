# Compare context policies

## Bound the next request

Use one consistent unit and the actual serialized form. For a shared window, let `B` be the smaller of the input cap and the shared limit minus the completion reserve. For separate limits use the input cap and check the completion against its own cap.

```text
room_for_payload = B - input_before_result - result_wrapper - uncertainty_reserve
```

If the result already appears in the counted input, account only for the additional material. If the request is too large even with an empty result, shrink earlier eligible state or stop. A summary operation can itself overflow. Measure the summarizer's input separately.

For a hypothetical request with a shared limit of 12,000, an output reserve of 2,000 and 9,400 already occupied by serialized input, wrappers and uncertainty, only 600 remain. A 900-unit result needs a smaller page, a reference or an earlier reduction. Prefix reuse cannot change this arithmetic.

## Test reversible masking

Use a resolved tool call with an independent check on the stored content. A possible replacement payload is

```json
{
  "call_id": "build-27",
  "status": "ok",
  "finding": "Dependency lock matches release r7",
  "source": "build-27/deps@r7",
  "omitted": "full dependency listing"
}
```

Keep any transport-level tool result envelope intact. Store the full payload first, read it back as the intended consumer, verify its version, and publish the replacement only if both storage and retrieval succeed. On a stale, expired or unauthorized reference, preserve the active copy if permitted. Otherwise report the evidence gap. Never route around the access check.

Also test a repeated read, a changed source and a worker with no access. The first should recover the original material. The second must resolve to the recorded version or report it as unavailable. The last should reveal no protected payload.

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
