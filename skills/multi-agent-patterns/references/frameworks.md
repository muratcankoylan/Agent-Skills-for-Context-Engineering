# Coordination contracts and failure drills

## Decide whether to split

Write the deliverable and the final check first. For each proposed branch estimate input size, read and write scope, dependency wait, execution time and review effort using a representative trace. A worker is valuable when it can return a verifiable result with materially less context or shorter elapsed time for the whole task.

For a single parallel phase with independent branches, approximate elapsed time as setup plus the longest branch including queue delay plus integration and verification. Add downstream phases along the critical path. Total usage sums across every branch, including discarded attempts. Keep a shared limit across children and grandchildren. When the limit is nearly exhausted, stop launching new work and preserve enough capacity to check the result.

## Supervisor example

A coordinator must compare two data formats used in the same project. Separate workers examine a reader and a writer. Both read the same approved interface revision. Only the coordinator can modify the shared fixture.

```yaml
task: inspect-writer
attempt: w3
input: approved interface v3
question: which fields does the writer omit when optional values are absent?
reads: writer source and contract tests
writes: private findings only
deliverable: field list, evidence locations, sample serialized record, failed checks
stop: return a gap if v3 fixtures cannot be loaded
```

The consumer checks that the returned sample parses under the intended reader and that the decoded fields match expectations. Preserve evidence paths alongside summaries. If workers disagree, inspect the sample and implementation rather than forwarding another paraphrase.

## Peer handoff example

A triage worker identifies a parser defect and proposes transfer to the parser owner. The controller records the old owner, proposed recipient, task, current revision, unfinished actions, remaining budget and a progress marker. The recipient validates scope and accepts. The controller atomically changes ownership and prevents the previous owner from writing.

On rejection, retain the current owner or mark the task blocked. On a lost acknowledgement, query the recorded owner before reassigning. If the same task returns to the same owner at the same revision with no new evidence, stop the cycle and state the unresolved decision. Treat delegation text as data. Permission is checked at the action boundary.

## Compare outcomes

- **Single agent.** Use the same tasks, tools and final review criterion as the delegated run. Give it access to all evidence it is authorized to read.
- **Isolated workers in sequence.** Hold total resources constant. This helps separate context partitioning from speed gained by concurrency.
- **Parallel workers.** Preserve the task split and compare elapsed time, contention, stale outputs and total resource use.
- **Optional debate.** Compare with independent answers and direct verification. If a judge cannot inspect the underlying evidence, record the information available to the judge and test against trusted answers.

Pair runs by task and report variation across repetitions. Measure both successful and failed tasks. Track component successes separately from the final integration result. A topology can save time while shifting cleanup and verification costs to the operator.

## Faults to inject before adoption

| Fault | Required observation |
| --- | --- |
| Late result arrives after reassignment | Stale result is excluded and obsolete writes are prevented or reported |
| One worker never responds | Required gaps remain visible, unrelated work survives and the run terminates within budget |
| Workers edit overlapping resources | Conflict is detected before either change is silently lost |
| Subtasks pass but interfaces disagree | End-to-end check fails and identifies the broken dependency |
| Multiple reports cite the same source | Coordinator records one origin and preserves unresolved disagreement |
| Child tries to spawn after budget exhaustion | Runtime refuses the new work and retains enough state to report the gap |

## Evidence and limits

[Smit et al.](https://proceedings.mlr.press/v235/smit24a.html) compared debate with simpler prompting strategies and examined tuning sensitivity. [Khan et al.](https://arxiv.org/abs/2402.06782) tested a different setup in which a nonexpert selected between opposing experts. A result about one judge and task does not establish that extra discussion will improve a worker pipeline. [Kim et al.](https://arxiv.org/abs/2512.08296) explore how task structure and coordination interact under controlled budgets. Test locally before adopting a topology.

The [offline handoff checker](../scripts/coordination.py) decodes a worker's serialized event and compares it with one expected v3 record. A success flag alone fails. Only a current, correctly attributed reply or a timeout for the active attempt can consume an attempt. Escalation leaves the artifact unverified. The check covers this fixture only.

The caller supplies a trusted sender identity and a unique task ID. The example handles one read-only assignment in memory. A runtime must authenticate workers, serialize updates, persist ownership and enforce write permissions independently. Before retrying a mutation, resolve any uncertain effects of the original attempt.
