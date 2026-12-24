---
name: compaction-control-profiling
description: "Profile when a model compacts context across workloads and budgets. Measure timing, compression, archive retrieval and serving cost to choose between model and harness control."
---

# Decide who should compact context

Find a task where the model actually faces a full window. Finishing before the first warning gives little evidence about its ability to manage pressure. Finishing after a fallback may tell you more about the harness. Make the decision separately for each model version, workload and budget range.

## Pair tasks at several context budgets

Record the model, prompt text and hash, tools, runtime, serving stack and current policy. Define success, unacceptable failures, a meaningful gain and an experiment budget before tuning. If traces are unavailable, deliver a test plan and leave the decision open.

Estimate demand from a generous run with compaction disabled. Divide peak serialized input by each candidate input budget after reserving the response. A truncated run gives only a lower bound. Include the deployment budget and halve or double it to bracket typical peaks. Count instructions, tool schemas, interface documentation and warnings against each limit.

Pair tasks from identical starting states. Alternate or randomize order, repeat attempts and hold the grader, budget and overflow fallback fixed. Protect instructions, later corrections and pending operations in both arms.

- **Harness control.** Fix the trigger, retained range, summarizer and its allowance.
- **Model control.** Refresh visible token usage at each decision. Let the model replace a settled range with its own summary. [Archive originals under stable tags](references/profiling-protocol.md#9-interface-contract) and log every read path. Reject split exchanges. Leave the view unchanged if archiving fails.

These policies differ in timing, retained scope and summary author. To test timing alone, vary just the trigger. If model state can persist independently of compaction, test each switch alone, both together and both off. Keep tools fixed. [OpenAI's ARC-AGI-3 report](https://openai.com/index/how-two-settings-tripled-our-arc-agi-3-scores/) examined retained reasoning and compaction on that benchmark. Measure both on the target workload. When the switches are coupled, report the combined effect.

## Read the trace before tuning

Compute [five measurements](references/profiling-protocol.md#5-metric-formulas) per budget. Separate distinct tasks, repeated attempts and individual calls.

| Observation | What to check |
| --- | --- |
| Few runs have an accepted model collapse | Distinguish no pressure, ignored warnings, rejected calls and automatic fallback. Confirm tool visibility. |
| The first collapse occurs at low fill | Verify the readout was current. Compare the same tasks with and without the timing cue at tight and loose budgets. |
| A warning is followed by an answer | Grade completeness. Test different warning wording while keeping the timing cue fixed. |
| Compression is large and few archives reopen | Inspect repeated searches. If outcomes worsen, restore omitted evidence in a replay. |

For a collapse at 24,000 input tokens followed by a request of 8,000, the factor is 3. The next request includes any new output, so this ratio can fall below one. Two reads from that collapse count as one reopened collapse. Divide distinct reopened collapses by all successful collapses, including terminal ones. Report a lower bound for incomplete read instrumentation. A timeout before the next request counts as a failed task and leaves the factor unavailable.

## Select a policy for each pressure range

Try a later timing floor when premature compaction loses evidence. If the floor suppresses useful calls, lower it or explicitly ask the model to compact when work remains. For incomplete answers after warnings, separately test “Space is low. Compact completed work and continue checking the remaining items.” Grade against the full list of requirements.

Test a hybrid as a separate policy. Suppose the input cap is 16,000 tokens, growth between decisions is bounded at 2,000 including wrappers and generated turns, and an ordinary turn uses 1,000. Try fallback at 14,000, warning at 12,000 and floor at most 11,000. [Recheck this order at every budget](references/profiling-protocol.md#8-hybrid-layering). Treat recent maxima as estimates and enforce the hard limit before every request.

[Report the assignment](references/profiling-protocol.md#11-report-template) with paired outcomes, uncertainty, failures, fallback use, total input, generation, prefill, summarizer calls and measured cost or latency. Keep the baseline when inconclusive. Confirm on fresh tasks at natural length. Repeat after model, prompt, workload or runtime changes. [Study results](references/evidence.md) from [Devoto et al.](https://arxiv.org/abs/2611.34147) illustrate how the choice can vary across models.
