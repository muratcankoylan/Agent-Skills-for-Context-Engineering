# Profiling Protocol Reference

This protocol adapts [Devoto et al.](https://arxiv.org/abs/2611.34147) and the [NOOA harness](https://github.com/NVIDIA-NeMo/labs-OO-Agents/tree/a621dfec587dd91f64170a6a9d12502422c098f2), checked 2026-12-24. The study conditions below support reproduction. The comparisons, reporting and deployment safeguards are local recommendations.

Plan the sweep in sections 1 to 3. Collect traces and compute metrics in sections 4 and 5. Interpret timing and select a policy in sections 6 to 8. Specify the interface and account for cost in sections 9 and 10. Report and requalify in sections 11 and 12.

## 1. Pressure Estimate

From an uncompressed trace or a run at the largest permitted budget, measure two quantities for each task. Record the largest serialized request as `peak_context`. Sum new tool outputs and model turns appended to history as `cumulative_new`.

Let `B` be the candidate input budget after any output reserve.

```text
peak_pressure       = peak_context / B
cumulative_pressure = cumulative_new / B
```

A peak pressure below one means the observed reference request fit. An early trigger can still fire, and another trajectory may need more space. Cumulative pressure measures turnover. A sliding window can stay below capacity while processing many windows' worth of events. For instance, 12,000 peak and 40,000 cumulative new tokens under a 16,000-token budget give ratios of 0.75 and 2.5 respectively. Treat an overflowing reference run as a lower bound on demand. Report individual task distributions and incomplete traces. The study gives no pressure ratios.

## 2. Conditions

Write down the conditions before running. The study compared the following policy bundles.

| Surface | Harness-driven | Model-driven |
| --- | --- | --- |
| Trigger | Fixed fraction of the budget | Model decision |
| Scope | Everything except the initial instructions and the most recent N events | Any tagged range the model selects |
| Summary author | A summarizer call issued by the harness | The acting model, inline |
| Model-visible surfaces | None | Interface docs, usage readout, timing instruction, pressure warning |
| Overflow fallback | Drop oldest, retry, fail after K attempts | Same |

The harness in the study triggered at 80% and kept N = 10 recent events. The separate model-controlled arm included advice to consider compacting at 85%. Both shared K = 3 as the failure limit (claim-compaction-control-study-setup). Hold the summarizer model constant across budgets in the harness-driven condition, or the baseline moves with the budget.

For a deployment comparison, protect later user corrections, policy and pending operations in both arms. Restrict fallback to settled, recoverable events. If no legal span can fit, count a failure. To isolate the trigger, add a matched arm that changes only when the same summarizer and retention rule run.

## 3. Budget Ladder

- Use a geometric ladder (each rung double the last). The study swept 8K to 512K in doublings, seven rungs on its document-research benchmark.
- Include the target budget and feasible rungs above and below typical demand. Flag any pressure regime the system cannot support.
- Enforce the budget as a hard limit on request size, measured with the same tokenizer that produces the usage readout.
- Count system prompt, tool definitions, and interface docs against the budget. At the smallest rungs they can consume most of the window. Record fixed overhead at each budget and flag infeasible rungs where even one required result cannot fit.

## 4. Trace Schema

Append events to a per-run log. Include a run identifier, task identifier, replica, policy revision, model and budget in the log header. Example record shapes follow.

```text
request     {task, turn, input_tokens, budget, fill, cached_tokens?, prefill_tokens?}
compaction  {task, turn, caller, collapse_id, range_tag, events_archived,
             input_tokens_at_decision, fill_at_decision, summary_tokens,
             archived_tokens, outcome}
reopen      {task, turn, tag, collapse_id, fill}
warning     {task, turn, fill, text_version}
fallback    {task, turn, events_dropped, attempt}
doc_read    {task, turn, target}
episode_end {task, turn, outcome, score, error?}
```

Use `fill = input_tokens / budget`. Record the most recent displayed usage, the decision turn it described and the `text_version` for each model-visible message. Mark stale or missing readouts. Distinguish model, scheduled and fallback calls in `caller`. Join the next request to each successful collapse in the same run. Mark a terminal collapse with no following request as missing that denominator. Keep rejected calls and fallback actions separate.

## 5. Metric Formulas

```text
uptake                 = tasks with >= 1 compaction / all tasks
attempted              = tasks with any model call to compact / all tasks
rejected_only          = tasks with >= 1 call and every call rejected / all tasks
never_needed           = tasks with 0 calls, 0 warnings, 0 fallbacks / all tasks
declined               = tasks with 0 calls and (>= 1 warning or >= 1 fallback) / all tasks
compression_factor(c)  = c.input_tokens_at_decision / c.input_tokens_next_request
reopen_rate            = compactions with >= 1 later reopen of an archived child / all compactions
first_compaction_fill  = median over tasks of fill_at_decision for the first compaction in the task
warning_resolution     = distribution over {answer, compact, docs_then_compact,
                         inspect_then_compact, other} for the first warning in each task
```

Compute per model, budget, prompt and policy. Count each task attempt once in the task denominator. Count all model requests to compact as calls. Only accepted model calls count as compactions in this profile. Report scheduled and fallback actions separately. Break out failed and unobserved outcomes separately. A rejected request is evidence of an attempt. Report attempts, distinct tasks, failed calls, missing fields and incomplete traces. For an empty denominator return unavailable. The labels `never_needed` and `declined` are observed event patterns. Confirm that the task finished correctly before interpreting no warnings as spare capacity.

- `compression_factor` uses the next request as denominator, so the output of the compacting call is included. Report the median and spread for valid pairs. Values below one mean the context grew. If several collapses share a next request, flag the shared measurement.
- `reopen_rate` counts interface retrievals only. Separately count post-collapse calls that repeat a call from inside the archived span. Check parameters and revisions to distinguish recovery from a legitimate refresh.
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
| E | Two rejected model requests, automatic fallback, answer | Correct |

B and D count toward model uptake (2/5). B has two reads from the same collapse, so the reopen rate is 1/2. D contributes no compression factor because there was no subsequent request. Keep D in both denominators. E counts toward attempted use (3/5) and rejected-only use (1/5). Its policy succeeded after fallback without any accepted model call. The trace alone cannot establish why it succeeded.

A finished with no observed pressure. C saw pressure and never tried the interface. C and D remain failures even if B's compression factor looks favorable.

## 6. Timing Ablation

Run the same tasks at one tight and one loose budget, each with and without the timing instruction. Match seeds where possible.

| Observation | Conclusion | Next arm |
| --- | --- | --- |
| Absent arm compacts at much lower fill, loose-budget score drops | Early compaction could lose useful state | Try a later trigger than the observed early calls and inspect lost facts |
| Absent arm compacts at much lower fill, loose-budget score holds | Context anxiety without a measured accuracy cost | The floor may be optional. Compare cumulative input and prefill before keeping early compaction |
| Present arm has near-zero uptake, absent arm compacts | The instruction may suppress use. Check whether the instructed runs reach a warning or fallback | Lower the floor or add an explicit request to compact when work remains |
| Both arms compact near the same fill | No observed timing difference | Check whether the study can resolve a meaningful effect before dropping the instruction |
| Neither arm compacts and tasks reach the fallback | Control appears unused | Check interface availability and failed attempts before testing a reworded warning |

Two models in the study compacted earlier and scored worse than the harness baseline at large budgets without the timing instruction. A third began compacting early without it and showed no comparable accuracy change. With it, this model almost never compacted. The companion post notes it often finished before compaction was needed. Suppression remains a hypothesis to test on matched high-pressure trajectories. A fourth model was less sensitive (claim-compaction-control-context-anxiety).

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

One study on one harness measured median compression factors of 1.5x to 3.7x and reopen rates of 3.5% to 18.6% across four models (claim-compaction-control-compression-reopen). Calibrate local thresholds against task outcomes.

## 8. Hybrid Layering

The hybrid is a local proposal. Size the triggers so the model can act before the harness intervenes.

```text
timing floor  <  pressure warning  <  harness fallback threshold  <  hard limit
```

Start with a conservative bound on growth between decisions. Include one large result, generated turns and protocol overhead. The observed maximum is an estimate unless the runtime enforces it. Place the fallback one such increment below the hard limit and the warning one increment below fallback. Cap the calibrated timing floor at least one ordinary turn below that warning. Recompute the order at every budget.

For example, a 16,000-token input cap with a 2,000-token growth allowance and 1,000-token ordinary turn allows a floor up to 11,000. At an 8,000-token cap the same increments place fallback at 6,000 and the warning at 4,000. Carrying over the earlier floor as a fraction gives 5,500, already past the warning. The new floor must be at most 3,000 under these assumptions. If that invites premature compaction, bound the result more tightly or select a single policy. Reject a configuration with inverted triggers.

Log which layer fired. Frequent fallback warrants a direct comparison against harness-only operation. Evaluate the hybrid on matched tasks before adopting it.

## 9. Interface Contract

The reference harness supplies collapse, archive and retrieval (claim-compaction-control-reference-interface). Add logging to every route that can return archived material. Expose a short tool description, keep detailed instructions available on request and measure the extra turn when a worker consults them under pressure.

| Operation | Behavior |
| --- | --- |
| `collapse(start_tag, end_tag, summary_text)` | Archive the inclusive range, insert one summary event at its position, return the range tag |
| `get(tag)`, index access, history query | Return active or archived events. Log any archived read regardless of path |
| `keys()` | List active tags, including range tags of summaries |
| Summary event | Carries range tag, children tags, summary text, and a one-line hint for expanding it |

Preserve the following behavior across retries.

- Flatten a partial overlap into one summary covering the union.
- For an exact repeat, preserve the current text on omission or `None`. Replace it when given a string. An empty string clears it.
- Reject a range strictly inside an existing summary, leave history unchanged and explain how to rewrite it.
- Log a new range without summary text as truncation. Keep its marker for later retrieval.
- Reject a collapse that splits a tool exchange, includes a pending operation or touches protected records. If an eligible range can be widened, preview and validate the complete range first.
- Bind the summary to the original event IDs and a unique collapse revision. Keep it as generated data. Check access on every read and fail without changing the active view if archiving fails.

## 10. Cost Accounting

- Sum `input_tokens` over all requests, including cached input, to obtain `cumulative_input`. This matches the document-research plots. The ML-engineering plots include output too.
- Measure `prefill_tokens` at the serving engine. An exact prefix cache recomputes from the first changed token onward. Eviction and block boundaries may shorten the hit further. If the engine does not report reuse, label estimates and leave unobserved costs unknown.
- Suffix KV reuse can reduce prefill while leaving cumulative input unchanged. Measure the length of the surviving suffix before investing in serving changes (claim-compaction-control-suffix-kv-reuse).
- Account for inline summary generation as output from the acting model. Include each separate harness summarizer request and any retries.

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
