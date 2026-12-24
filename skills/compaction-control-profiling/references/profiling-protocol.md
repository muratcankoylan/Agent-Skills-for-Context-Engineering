# Profiling Protocol Reference

This protocol adapts [Devoto et al.](https://arxiv.org/abs/2611.34147) and the [NOOA harness](https://github.com/NVIDIA-NeMo/labs-OO-Agents/tree/a621dfec587dd91f64170a6a9d12502422c098f2), checked 2026-12-24. The study conditions below support reproduction. The comparisons, reporting and deployment safeguards are local recommendations.

Plan the sweep in sections 1 to 3. Collect traces and compute metrics in sections 4 and 5. Interpret timing and select a policy in sections 6 to 8. Specify the interface and account for cost in sections 9 and 10. Report and requalify in sections 11 and 12.

## 1. Pressure Estimate

Use existing uncompressed traces or run the task set without compaction at the largest authorized budget. For each task record

- `peak_context`: the largest request size in tokens.
- `cumulative_new`: the sum of tokens added to history across the run (tool outputs plus model turns).

Let `B` be the candidate input budget after any output reserve.

```text
peak_pressure       = peak_context / B
cumulative_pressure = cumulative_new / B
```

A ratio below one means the observed reference request fit. An early trigger can still fire, and a different trajectory can need more space. Treat an overflowing reference run as a lower bound on demand. Report individual task distributions and incomplete traces. The study gives no pressure ratios.

## 2. Conditions

Write down the conditions before running. The study compared the following policy bundles.

| Surface | Harness-driven | Model-driven |
| --- | --- | --- |
| Trigger | Fixed fraction of the budget | Model decision |
| Scope | Everything except the initial instructions and the most recent N events | Any tagged range the model selects |
| Summary author | A summarizer call issued by the harness | The acting model, inline |
| Model-visible surfaces | None | Interface docs, usage readout, timing instruction, pressure warning |
| Overflow fallback | Drop oldest, retry, fail after K attempts | Same |

Study values for orientation: trigger at 80%, N = 10, timing instruction at 85%, K = 3 (claim-compaction-control-study-setup). Hold the summarizer model constant across budgets in the harness-driven condition, or the baseline moves with the budget.

For a deployment comparison, protect later user corrections, policy and pending operations in both arms. Restrict fallback to settled, recoverable events. If no legal span can fit, count a failure. To isolate the trigger, add a matched arm that changes only when the same summarizer and retention rule run.

## 3. Budget Ladder

- Use a geometric ladder (each rung double the last). The study swept 8K to 512K in doublings, seven rungs on its document-research benchmark.
- Include the target budget and feasible rungs above and below typical demand. Flag any pressure regime the system cannot support.
- Enforce the budget as a hard limit on request size, measured with the same tokenizer that produces the usage readout.
- Count system prompt, tool definitions, and interface docs against the budget. At the smallest rungs they can consume most of it; record the fixed overhead per rung and drop rungs where the editable region is too small to hold one tool output.

## 4. Trace Schema

Append events to a per-run log. Include a run identifier, task identifier, replica, policy revision, model and budget in the log header. Example record shapes follow.

```text
request     {task, turn, input_tokens, budget, fill, cached_tokens?, prefill_tokens?}
compaction  {task, turn, collapse_id, range_tag, events_archived,
             input_tokens_at_decision, fill_at_decision, summary_tokens, outcome}
reopen      {task, turn, tag, collapse_id, fill}
warning     {task, turn, fill, text_version}
fallback    {task, turn, events_dropped, attempt}
doc_read    {task, turn, target}
episode_end {task, turn, outcome, score, error?}
```

`fill` is `input_tokens / budget`. Record `text_version` for every model-visible surface. Join the next request to each successful collapse in the same run. Mark a terminal collapse with no following request as missing that denominator. Keep rejected calls and fallback actions separate.

## 5. Metric Formulas

```text
uptake                 = tasks with >= 1 compaction / all tasks
attempted              = tasks with any model call to compact / all tasks
rejected_only          = tasks with only rejected model calls to compact / all tasks
never_needed           = tasks with 0 calls, 0 warnings, 0 fallbacks / all tasks
declined               = tasks with 0 calls and (>= 1 warning or >= 1 fallback) / all tasks
compression_factor(c)  = c.input_tokens_at_decision / c.input_tokens_next_request
reopen_rate            = compactions with >= 1 later reopen of an archived child / all compactions
first_compaction_fill  = median over tasks of fill_at_decision for the first compaction in the task
warning_resolution     = distribution over {answer, compact, docs_then_compact,
                         inspect_then_compact, other} for the first warning in each task
```

Compute per model, budget, prompt and policy. Here “tasks” counts task attempts and “calls” includes all model requests to compact and “compactions” counts only successes. Break out failed and unobserved outcomes separately. A rejected request is evidence of an attempt. Report attempts, distinct tasks, failed calls, missing fields and incomplete traces. For an empty denominator return unavailable. The labels `never_needed` and `declined` are observed event patterns. Confirm that the task finished correctly before interpreting no warnings as spare capacity.

- `compression_factor` uses the next request as denominator, so the output of the compacting call is included. Report the median and spread for valid pairs. Values below one mean the context grew. If several collapses share a next request, flag the shared measurement.
- `reopen_rate` counts interface retrievals only. Add a companion count of tool calls after a compaction that repeat a call made inside the collapsed range; that captures recovery the archive log cannot see.
- Compute `first_compaction_fill` per budget. A budget where the model never compacted has no value, which is itself a result.
- For `warning_resolution`, follow the episode from the first warning until an answer or a compaction call. Classify `docs_then_compact` and `inspect_then_compact` by the first relevant read after the warning. Record whether the answer passed the grader independently. Put timeouts and unclassified cases in `other`.

### Worked trace

The following synthetic traces use one budget and one model-driven policy.

| Attempt | Events | Outcome |
| --- | --- | --- |
| A | Request, answer | Correct |
| B | Warning, documentation read, collapse events E to H, get F, get G, answer | Correct |
| C | Warning, answer | Incomplete |
| D | Warning, collapse events J to L, timeout before next request | Failed |

B and D count toward uptake. A has no observed pressure. C saw pressure and never used the interface. B has two reads from the same collapse and contributes only one reopened collapse to the numerator. D has no next request, so omit its compression factor and report that missing value. Retain D in the task denominator and include both completed collapses in the reopen denominator. C and D remain failures even if the surviving compression factors look favorable.

## 6. Timing Ablation

Minimum design: two budgets (one tight, one loose) by two arms (timing instruction present, absent), same tasks, same seeds where the stack allows.

| Observation | Conclusion | Next arm |
| --- | --- | --- |
| Absent arm compacts at much lower fill, loose-budget score drops | Early compaction could lose useful state | Compare a lower floor and inspect which facts are lost |
| Absent arm compacts at much lower fill, loose-budget score holds | Context anxiety without a measured accuracy cost | The floor is optional; compare cumulative input and prefill between arms before keeping early compaction |
| Present arm has near-zero uptake, absent arm compacts | The instruction may be suppressing use; confirm that present-arm tasks reach the warning or the fallback | Test a lower threshold and the paired floor-plus-expectation wording |
| Both arms compact near the same fill | No observed timing difference | Check whether the study can resolve a meaningful effect before dropping the instruction |
| Neither arm compacts and tasks reach the fallback | Control appears unused | Check interface availability and failed attempts before testing a reworded warning |

The study observed the first-row pattern in two models. A third model compacted early without the instruction and showed no comparable accuracy change, the second-row pattern; with the instruction it almost never compacted, the third-row pattern. The companion post notes that this model often finishes before compaction is needed, so reading its third-row behavior as suppression is this skill's inference, not the study's. A fourth model was less sensitive to the instruction (claim-compaction-control-context-anxiety).

## 7. Classification Criteria

Define success, a practically meaningful effect and tolerable uncertainty before tuning. For each task average repetitions within an arm, then subtract the corresponding baseline. Report the mean paired difference and the distribution by task type and pressure regime. If estimating an interval by resampling, resample independent tasks with both arms and all repetitions together. For related tasks, resample the parent unit. With too few independent tasks, report case-level outcomes and leave generalization open.

| Signal | Criterion |
| --- | --- |
| Unused control | A warning or fallback occurs without a successful call. Separate missing tools and rejected calls from no attempts |
| Little observed demand | Tasks succeed without warning, fallback or compaction and the reference trajectory fits |
| Context anxiety | First compaction begins earlier without the timing instruction. Compare like tasks and report any change in the set of tasks that compact |
| Costly early use | Loose-budget quality falls or spend increases in the early-compacting arm. Check lost evidence before selecting a floor |
| Suppression | Uptake drops in the instructed arm on matched pressure-heavy tasks. Inspect when each arm encounters its first warning |
| Aggressive calls | Median `compression_factor` is high relative to other models profiled on the same harness |
| Possible unrecovered loss | Large collapses, few reopens and degraded outcomes. Verify by restoring omitted evidence in a replay |
| Possible stop-on-warning | Incomplete answers follow warnings. Compare with different wording on the same tasks |

Keep the baseline for uncertain differences. If selecting a policy across multiple budgets and prompt variants, freeze the choice before evaluating on fresh tasks. State which comparisons were exploratory. A replicate range alone cannot establish equivalence.

Orientation only, from one study on one harness: median compression factors ranged from 1.5x to 3.7x and reopen rates from 3.5% to 18.6% across four models (claim-compaction-control-compression-reopen). Do not use these as cutoffs.

## 8. Hybrid Layering

Not evaluated in the study. Order the triggers by fill so each layer acts only if the one below it did not:

```text
timing floor  <  pressure warning  <  harness fallback threshold  <  hard limit
```

Starting points, derived from the top down: fallback threshold one large tool output below the hard limit, warning one large tool output below the fallback threshold, and floor at the calibrated per-model value, capped so that it stays below the warning with room for at least one ordinary turn. Size "one large tool output" from the recent maximum, as the self-managed-context skill describes for urgent bands.

Check the order at every budget, not once. The warning and fallback are sized in tokens from the hard limit, while a calibrated floor is usually a fraction of the budget. At tight budgets one large tool output is a large share of the window, so an uncapped floor can land above the warning or the fallback and the layers race instead of stacking. Validate `floor < warning < fallback < hard limit` when the run is configured and refuse to start otherwise. If the cap pushes the floor so low that it invites early compaction, that budget is too tight for a hybrid: cap tool output size or run a single policy there.

Log which layer fired. Frequent fallback warrants a direct comparison against harness-only operation. Evaluate the hybrid on matched tasks before adopting it.

## 9. Interface Contract

Minimum contract for a reversible collapse interface. Collapse, archive, and retrieval semantics follow the reference harness (claim-compaction-control-reference-interface); reopen logging is this skill's addition, since the reference harness does not log reads of archived events.

| Operation | Behavior |
| --- | --- |
| `collapse(start_tag, end_tag, summary_text)` | Archive the inclusive range, insert one summary event at its position, return the range tag |
| `get(tag)`, index access, history query | Return active or archived events; every path that returns an archived event logs a reopen |
| `keys()` | List active tags, including range tags of summaries |
| Summary event | Carries range tag, children tags, summary text, and a one-line hint for expanding it |

Edge cases to decide explicitly:

- Overlap with an existing summary: flatten to one summary covering the union.
- For an exact repeat, preserve the current text on omission or `None`. Replace it when given a string. An empty string clears it.
- Range strictly inside a summary: reject, leave history unchanged, and say how to rewrite.
- Log a new range without summary text as truncation. Keep its marker for later retrieval.
- Reject a collapse that splits a tool exchange, includes a pending operation or touches protected records. If an eligible range can be widened, preview and validate the complete range first.
- Bind the summary to the original event IDs and a unique collapse revision. Keep it as generated data. Check access on every read and fail without changing the active view if archiving fails.

## 10. Cost Accounting

- `cumulative_input`: sum of `input_tokens` over all requests in a run, cached or not. This is the study's token metric on its document-research benchmark (its ML-engineering plots use total input plus output tokens) and the right basis for comparing context policies on input volume.
- `prefill_tokens`: tokens the engine recomputed for a request. Under standard prefix caching this is everything after the first changed token. Where the serving stack reports it, compare policies on this as well; where it does not, state that cost was not measured.
- Suffix KV reuse changes `prefill_tokens`, not `cumulative_input`. Its benefit scales with the size of the unchanged suffix after an edit (claim-compaction-control-suffix-kv-reuse), so estimate that size from traces before investing in serving changes.
- Summaries written inline by the acting model cost output tokens in the main loop; harness summarizer calls cost a separate request. Include both.

## 11. Report Template

```text
Model and version:
Harness commit:
Prompt surfaces (hash and text): interface docs, readout format, timing instruction, warning
Task set: name, task count, replicate count, grader
Pressure: distribution of peak_pressure and cumulative_pressure at the production budget

Per budget, per policy: score (mean, min, max), fallback firings, cumulative_input
Per budget, model-driven: uptake, attempted, rejected_only, never_needed, declined, compression_factor (median, p5, p95),
                          reopen_rate, first_compaction_fill, warning_resolution
Timing ablation: arms, budgets, first_compaction_fill and score per arm

Assignment: policy per pressure regime, timing floor, layer order
Paired differences, uncertainty, critical failures and incomplete traces:
Fresh task results after policy selection:
Not measured:
Re-qualify on:
```

## 12. Re-Qualification Triggers

- Model or model version change, including a provider-side update under the same name.
- Any edit to interface docs, readout format or cadence, timing instruction, or warning text.
- A change to the overflow fallback or to the harness-driven threshold used as fallback.
- A shift in workload that moves `peak_pressure` across one.
- A serving change that alters cache behavior, when the assignment was justified on cost.
