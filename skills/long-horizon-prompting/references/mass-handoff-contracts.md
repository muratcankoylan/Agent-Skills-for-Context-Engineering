# What one worker must establish for the next

[Lee et al., Recursive Self-Improvement through Multi-Agent Self-Supervision](https://arxiv.org/abs/2610.12176) studied workflows for open-ended research tasks. In their MASS experiments, the same Qwen3.6-27B model performed work, evaluated results and revised workflows. The training procedure used eight synthetic tasks in finance, robotics and pharmacy. External judgments were withheld from that loop. See the [project page](https://pub.sakana.ai/mass/) and [implementation](https://github.com/SakanaAI/mass).

The engineering question here is what to put in a delegated assignment. Improving a handoff can be tested without adopting the paper's workflow search or weight updates.

## Workflow as a prompt

Separate the worker's responsibility, the instruction, the required evidence and the order of calls. A request for JSON gives a result shape. A usable handoff also specifies what has to be true before another worker consumes that result.

## Finding 1: task information moves into contracts and hops

The authors compared retained workflow text at iterations 3 and 11. Task specificity estimated from the text decreased for roles and instructions and increased for output contracts and call order. The direction held across two embedding models and two estimators. The sample covered 43 to 51 agents within 8 to 9 tasks. Agents in one workflow share information, so these are dependent observations. The comparison describes the text and supplies no causal estimate of performance from adding contracts (`claim-long-horizon-contract-information-shift`).

To test this locally, keep the model, tools and workload fixed. Compare a role description with the same instruction plus a handoff that names a specific failure. Include a case where the predecessor's output is syntactically valid but unsuitable for use.

## Check whether an input was available at decision time

The [paper's finance example](https://arxiv.org/html/2610.12176v1) puts checks on data splits and future information before subsequent modeling. A useful adaptation is to require the downstream worker to reconstruct those checks from the split manifest and source timestamps.

Suppose a row describes an event on Monday and becomes available on Wednesday. A replay of Tuesday's decision cannot use that row, even though its event timestamp precedes the decision. The three splits can also overlap at a boundary despite having different names.

```text
Data worker
Return the dataset revision, split manifest, time zone, interval convention,
source availability times and validation report. For each failed check,
include an offending record ID and both timestamps. Mark missing times unknown.

Verifier
Confirm the manifest covers the expected records and uses the agreed units.
Check split order, membership overlap and availability at each decision.
Recompute the checks from the same data revision and return the first
counterexample, if any. Report missing evidence separately from a pass.

Modeling worker
Start only after the verifier has accepted the exact revision and manifest.
Return the input identifiers alongside model results. A different split
requires another check before these results can be used.
```

For half-open splits, one interval can end exactly where the next starts. An instruction demanding a strict gap would exclude that valid boundary. If the evaluation requires a gap for another reason, state its duration and justification. A boolean flag without the interval convention cannot resolve the distinction.

## Route failed checks back to their owner

In the paper, an evolved workflow included schema checks, rules for suspicious values and bounded requests for repair. Some heuristics were specific to one task. A surprisingly strong result can justify inspection without proving the result is invalid. Reject a nonfinite value where a finite result is required. Treat a missing metric as unresolved and record why.

A repair request for the Tuesday example could read

```text
Return to the data worker. Record R7 was available Wednesday but appears
in Tuesday's features. Rebuild the affected split using availability time.
Keep the target definition and evaluation period unchanged. Return the
new manifest and a replay proving R7 is excluded on Tuesday and eligible
on Wednesday. Use the controller's remaining retry allowance.
```

On receipt, invalidate the downstream features, model and report that used the old split. Preserve unrelated inputs. If the worker cannot access availability timestamps, stop dependent work and record the gap. Repeating the same request cannot create the missing evidence.

## Distinguish experiment instructions from learned workflows

The authors supplied execution instructions for collecting trajectories. Workers received bounded assignments, explicit workspace paths, required inputs, verification commands and reporting obligations. The orchestrator checked results before starting dependent work. These were choices by the experimenters. They need separate evaluation when adapting the workflow.

In a new environment, confirm the receiving worker can actually open the named artifact. A controller running in a different filesystem may need a versioned store in place of a local path. Check execution records before reporting that another agent completed a task.

## Finding 2: the reviser can be the bottleneck, not the reviewer

With the executor fixed, changing only the evaluator improved workflow search less than changing both evaluator and optimizer. The original homogeneous setup eventually achieved unanimous external wins on 11 of 12 tasks (`claim-long-horizon-reviser-bottleneck`). This finding concerns how quickly a workflow was found.

Measure what happens after a correct finding. Give the reviser the exact failure, evidence, scope and acceptance test. Count how often it fixes the failure, introduces a regression or returns without attempting the repair. If the auditor was correct but repairs fail, inspect the reviser's evidence and tools before investing in a stricter judge.

## Finding 3: one run is an anecdote

For one task, matching workflow files, rendered prompts and seed produced opposite outcomes. One episode finished and won six external judgments. The other halted under loop detection and lost all six (`claim-long-horizon-run-variance`).

Repeat matched trials. Preserve early terminations, tool outages and charges. Report both how often a usable workflow was found and how often it completed successfully on replay. Keep an independent test outside the optimization loop. A fresh context can still reproduce a shared model's mistake. Give the verifier a known failure and a legitimate boundary case before using its reports to select a candidate.

The paper reports uneven transfer across research and software tasks. Re-evaluate on the intended workload before adopting its coordination policy.
