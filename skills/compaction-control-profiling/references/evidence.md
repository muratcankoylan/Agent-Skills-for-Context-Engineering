# Evidence Reference

Devoto, Vem, Safavi, Kariyappa, Tseng, Furgale and Silveira Cabral compared two compaction policies in [Letting Models Manage Their Own Context: Where We Stand](https://arxiv.org/abs/2611.34147) (NVIDIA, v1, 2026-11-25). These notes also use the companion dev-notes post of 2026-11-23 and the public [NOOA harness at a621dfe](https://github.com/NVIDIA-NeMo/labs-OO-Agents/tree/a621dfec587dd91f64170a6a9d12502422c098f2), Apache-2.0. The study and code were checked on 2026-12-24.

The model, prompt, harness and workload jointly determine the observed behavior. Use these results to choose comparisons. Measure the policy again on the deployment stack.

Start with [study setup](#study-setup) and [accuracy against budget](#accuracy-against-budget). For timing changes see [interface uptake](#interface-uptake), [response to the first pressure warning](#response-to-the-first-pressure-warning) and [context anxiety](#context-anxiety). For measurement details see [token usage](#token-usage), [suffix KV reuse](#suffix-kv-reuse), [reference interface](#reference-interface) and [limitations](#limitations-stated-by-the-authors).

## How to read the figures

The report gives its results in prose and plots, with no numeric tables or appendix.

- Figure 6 has per-model bar labels. The prose confirms them after rounding.
- Figure 5 gives individual bars for three models described only as a range in the prose. Their assignment below assumes the same axis order as Figure 6. Check the plot before relying on their ranking.
- Read Figures 3, 4, 10 and 11 directly for individual budget scores, Figure 7 for the smaller segments, and Figure 13 for individual benchmark and policy bars.
- The report and post omit the exact timing instruction, warning text and experiment configurations. The public harness ships a default nearly-full line, but the report does not say whether the study used it. No public release of the suffix KV reuse prototype was found at retrieval.

## Study Setup

claim-compaction-control-study-setup

| Element | Value |
| --- | --- |
| Harness | NOOA, one harness for both conditions |
| Harness-driven condition | At 80% of the context budget the harness summarizes earlier history, keeping the initial instructions and the 10 most recent events verbatim |
| Model-driven condition | Context API, live context-usage indicator, instruction to consider compacting only once usage reaches 85%, and a context-pressure warning added to the request near the limit |
| Budgets | 8K to 512K tokens, each a hard limit on request size. OfficeQA Pro v2 shows seven budgets, each twice the previous one. Some MLE-bench Lite panels omit a rung for some models |
| Overflow fallback | Remove oldest events and retry. Count a wrong answer after three failures |
| Models | GPT-6.1 Sol, Kimi K3, DeepSeek V4 Pro, Claude Opus 5.5 |
| OfficeQA Pro v2 | 90 questions over a large pre-parsed document corpus. Score equals passes divided by all 90 trials including errors. Points average replicates equally with min to max bars |
| MLE-bench Lite | 22 Kaggle competitions. Scores average leaderboard percentiles with missing results counted as zero |

The 80% trigger belongs to the harness condition. The 85% timing instruction is a cue in a separate experimental condition. Combining both in one controller would usually allow the harness to act first.

## Accuracy Against Budget

claim-compaction-control-tight-budget-gain

On OfficeQA Pro v2 at 32K, GPT-6.1 Sol scored 21% with harness control and 56% with model control. The largest gains occurred under tight budgets and narrowed as budgets grew. Kimi K3 also led the harness baseline under pressure. DeepSeek V4 Pro improved less. Claude Opus 5.5 trailed the harness baseline until the policies converged at larger budgets.

The study applied no additional training. The authors had no details of the models' original training.

claim-compaction-control-low-demand-benchmark

The effect on MLE-bench Lite was much smaller and confined to the tightest budgets. The authors suspect its tasks demand less context. They did not measure demand, so this remains a hypothesis.

## Interface Uptake

claim-compaction-control-uptake-variance

The study pooled budgets and counted model-driven tasks with at least one compaction call. The prose gives 4% for Claude Opus 5.5 and a range of 42% to 53% for the others. The individual values below follow Figure 5's bar labels in axis order.

| Model | Tasks with a compaction |
| --- | --- |
| DeepSeek V4 Pro | 53% |
| Kimi K3 | 45% |
| GPT-6.1 Sol | 42% |
| Claude Opus 5.5 | 4% |

The companion post adds that Claude Opus 5.5 often finishes before compaction is needed. Pooled uptake therefore mixes two cases, never needed and declined, which is why the skill splits them.

## Aggressiveness and Reopening

claim-compaction-control-compression-reopen

| Model | Median compression factor per call | Compaction calls later reopened |
| --- | --- | --- |
| GPT-6.1 Sol | 3.7x | 18.6% |
| Kimi K3 | 2.1x | 6.9% |
| DeepSeek V4 Pro | 1.8x | 3.5% |
| Claude Opus 5.5 | 1.5x | 14.1%, noisy because calls are rare |

Reopen values come from bar labels. The prose rounds them to 19%, 7%, 3% and 14%.

The compression factor divides request input tokens at the decision by input tokens in the next request, including the executed cell's output. A factor of two means the request halved in size. Below one, it grew. The authors pool confirmed calls across budgets.

A call counts as reopened if an archived event was retrieved later through the context API. The authors describe the rate as a lower bound.

The authors interpret GPT-6.1 Sol's combination of selective use, high compression and later retrieval as evidence of proficiency with this interface. Its performance on a new workload still needs testing.

## Response to the First Pressure Warning

claim-compaction-control-warning-response

64K budget. Each episode is followed from the first context-pressure warning until it ends with an accepted final answer or a compaction call.

| Model | Dominant resolution |
| --- | --- |
| GPT-6.1 Sol | Reads the API docs, then compacts (69% of episodes) |
| Kimi K3 | Compacts straight away (49%) |
| DeepSeek V4 Pro | Inspects event history, then compacts (46%) |
| Claude Opus 5.5 | Returns an answer in most episodes instead of compacting |

The text gives no share for Claude Opus 5.5. Inspect the plot before quoting one.

## Context Anxiety

claim-compaction-control-context-anxiety

At each budget, the authors report the median fraction of the window used when a task first compacts. Read alongside the share of tasks that actually compacted. A change in the composition of this group can move its median.

| Model | With the 85% instruction | Without it |
| --- | --- | --- |
| Kimi K3, 128K budget | About 84% | 29% |
| DeepSeek V4 Pro, 256K budget | 83% | 40% |
| Claude Opus 5.5, 128K budget | Almost never compacts | Compacts regularly, median 16% |
| GPT-6.1 Sol | No value given | Described as less sensitive, no value given |

At budgets of 128K and above, Kimi K3 and DeepSeek V4 Pro score about 8 points below the harness baseline without the timing instruction. GPT-6.1 Sol and Claude Opus 5.5 show no comparable change.

The term follows Igbinedion et al., "Lost in Context: Addressing Context Anxiety in Large Language Models" (arXiv 2607.21616), on models that misjudge their remaining token budget. That paper was not retrieved for this skill and is cited here only as the origin of the term.

claim-compaction-control-rollout-penalty

The authors cite the Kimi K3 report (arXiv 2607.24653) for a reward of -1 on trajectories exceeding a per-problem token budget. This review did not retrieve the Kimi report. The observation is secondary and its proposed link to early compaction remains speculative.

## Token Usage

claim-compaction-control-token-savings

OfficeQA Pro v2, cumulative input tokens per run, counting all input tokens at every turn whether cached or not.

| Model and budget | Harness-driven | Model-driven |
| --- | --- | --- |
| Kimi K3, 32K | 62M tokens, 41% score | 36M tokens (41% fewer), 43% score |
| Kimi K3, 64K (inferred from metric and score scale, benchmark unnamed in the source sentence) | 52% score | About 11% fewer tokens, 57% score |
| GPT-6.1 Sol | Baseline | No comparable saving |

Other models fall in between. Runs below 95% trace coverage were excluded from the OfficeQA Pro v2 token plot. The MLE-bench Lite plot uses a different metric, total input plus output tokens.

## Suffix KV Reuse

claim-compaction-control-suffix-kv-reuse

- Prototype in the SGLang serving engine with Qwen3.6-27B at a 32K context, compared with standard prefix caching.
- Paired with the model-driven context API, prefill compute per request fell by 4 to 15% across OfficeQA Pro, MLE-bench Lite, and the DeepSWE coding benchmark, and the prose reports no measurable impact on task accuracy.
- Figure 13 also plots the harness-driven policy. Its bars are not assigned to series here, but at least one prefill reduction is near 1%, so the 4 to 15% range does not describe both policies. Two of the six plotted reward deltas are larger in magnitude than their printed error. The authors report no measurable impact. Read the figure before citing a per-benchmark or per-policy value.
- Savings were largest on OfficeQA Pro, where the suffix surviving an edit averaged about 10K tokens, roughly 60% of the prompt. Tool calls retrieve long documents that remain in context.
- The prototype approximates full recomputation. The study covered prefill compute on one open model and one engine. End-to-end latency and cost were unmeasured.

For a second implementation, consult the Suffix Cache Reuse Configuration section of the self-managed-context skill if installed.

## Reference Interface

claim-compaction-control-reference-interface

The following behaviors belong to the pinned public harness. The report leaves any experimental overrides unspecified.

- `EventsApi.collapse(start_tag, end_tag, summary_text=None)` archives an inclusive tag range into one summary event and returns the range tag, for example `"2..40"`. For a new range with `summary_text=None` it inserts a textless marker (truncation).
- Archived originals remain readable by their own tags through `get` (returns nothing if missing) and index access (raises if missing). A summary lists its children tags.
- A collapse whose range overlaps existing summaries flattens to one summary. On an exact repeat, omission or `None` keeps the current text. A string replaces it and an empty string clears it. A range strictly inside an existing summary raises an error and leaves history unchanged.
- The events interface is hidden from the model by default and is enabled per agent. When enabled, the agent prompt tells the model to read the interface documentation before first use.
- The usage readout renders tokens used over the usable window with a percentage, appends a one-line reminder of the collapse call, and adds a nearly-full line when utilization of the usable window exceeds 80% or when any context block or event has been evicted or dropped. The default policy checks after five visible turns and skips the snapshot if no live block changed.
- The harness documentation notes that a collapse can separate a model response from the tool-call batch it issued. The harness accepts that split without expanding it and omits incomplete batches from the request.

Tag lookup, index access and history queries can return archived events. None logs the read. The study counted reopens from traces. The local protocol adds instrumentation to all three paths.

## Limitations Stated by the Authors

- With 90 questions and 22 competitions, small differences between strategies or models may be inconclusive.
- Shrinking the budget simulates pressure. Long tasks can also introduce staleness and drift. The drop-oldest fallback can itself affect scores.
- Training details for all four models are unknown. Earlier exposure to similar tools is one untested explanation for the strongest model's results.
- Suffix KV reuse was evaluated with one open model in one serving engine.

## Additional Limits for This Skill

These comparisons come from a single study. Its authors describe their tight-budget finding as consistent with *Context Language Models* (arXiv 2609.37725), a study of coding-agent harness design (arXiv 2609.20804) and MEMENTO (arXiv 2604.09852). Only the first was retrieved for this collection. It used a different interface and different models.

The interpretations, selection procedure, hybrid triggers, warning example and pressure estimates in this skill are local proposals. The study varied models, budgets and the presence of one timing sentence. It did not measure demand ratios, test new versions or try alternative wording. Repeating the comparison after those changes is a precaution.
