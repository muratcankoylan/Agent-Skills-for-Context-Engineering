---
name: compaction-control-profiling
description: "Profile when a model compacts context across workloads and budgets. Measure timing, compression, archive retrieval and serving cost to choose between model and harness control."
---

# Choose who controls compaction

Find a workload where the model has to make the decision. A correct answer before the first warning tells you little about whether the model can manage a full window. A correct answer after an automatic fallback may owe its success to the harness.

## Pair tasks at several context budgets

Record the model revision, prompt, tools, serving stack and current policy. Define the required outcome, unacceptable failures, meaningful gain and trial budget before tuning.

Estimate demand from a generous reference run with compaction disabled. Divide peak serialized input by each proposed input budget. A truncated trace gives a lower bound. Include the deployment budget and progressively halve or double the limit to bracket typical peaks. Count fixed instructions, tool schemas and interface documentation against each limit.

Run each task under both policies from the same starting state. Vary order, repeat attempts and keep the grader, hard limits and overflow fallback fixed. Protect current instructions, later corrections and pending operations in both arms.

- **Harness control.** Fix the trigger, retained range, summarizer and its budget.
- **Model control.** Provide a usage readout and a tool to collapse a settled range into a summary. Archive originals by stable tag before replacement. Reject split exchanges and leave the view unchanged if archiving fails. Log reads through every retrieval path.

These arms compare complete policies. To isolate timing, change only the trigger while holding summarization and retention fixed.

If the host can carry forward model state independently of compaction, cross these switches in a second experiment. Compare neither, carry alone, compaction alone and both. Keep tool availability fixed. [OpenAI’s ARC-AGI-3 report](https://openai.com/index/how-two-settings-tripled-our-arc-agi-3-scores/) illustrates why a harness comparison can combine these effects. If the host couples them, report the bundle.

## Read the trace before changing the prompt

For each budget, use the [trace schema and metric definitions](references/profiling-protocol.md) to distinguish the following cases.

| Observation | Check next |
| --- | --- |
| Few attempts include a successful collapse | Separate no pressure, ignored warnings, rejected calls and hidden fallbacks. Verify the model could see the tool. |
| First collapse happens at low fill | Compare runs with and without the timing instruction at tight and loose budgets. Check which tasks compacted in each arm. |
| The model answers immediately after a warning | Grade completeness. If work remains, test a warning that names the next action. Change warning wording separately from the timing cue. |
| Large collapse, few archived reads, worse answers | Restore the omitted evidence in a replay. Check for repeated tool calls that bypass the archive. |

For each collapse, retain the run and range IDs, triggering input size, budget, result, next input size and links to archive reads. Count calls and distinct affected tasks separately. Divide reopened collapses by successful collapses, including those at the end of a run. If retrieval paths are unobserved, report a lower bound.

For example, a collapse at 24,000 input tokens followed by a request of 8,000 gives a compression factor of 3. Two later reads of its children count as one reopened collapse. If the run instead times out before the next request, record a failure and leave the factor unavailable.

## Select a policy for each pressure range

Test a later timing floor when early collapse loses evidence. If the floor suppresses useful calls, lower it or clarify the expected action. For a hybrid, leave room for tool bursts between the floor, warning, fallback and hard limit. Test it as a separate policy.

Compare paired task outcomes and uncertainty, failures, fallback use, cumulative input, generation, prefill and measured cost or latency. Include summarizer calls. Retain the baseline for inconclusive results. Confirm the choice on fresh tasks and repeat after changes to the model, prompt, workload or runtime. Without traces, report a proposed experiment.

[Published comparisons](references/evidence.md) show differences across models and workloads. The [study](https://arxiv.org/abs/2611.34147) does not supply universal timing thresholds.
