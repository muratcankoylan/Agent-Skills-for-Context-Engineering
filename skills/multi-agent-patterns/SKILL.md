---
name: multi-agent-patterns
description: "Decide whether to split work among agents. Choose a supervisor, peer handoffs or a hierarchy, then define what each worker can see, change and return for verification."
---

# Choose a coordination pattern from the dependency graph

Start at the final check. Work backward to the artifacts it needs, who can write them and which inputs must agree. Split a branch when it can finish against a fixed input or needs an isolated context. Keep edits with one owner while each result changes the next worker's assumptions.

| Dependency | Assignment | Condition for joining the work |
| --- | --- | --- |
| Independent searches support one conclusion | A supervisor assigns distinct questions. | Inspect sources, [collapse duplicate origins](references/frameworks.md#resolve-apparently-unanimous-reports) and retain unresolved conflicts. |
| Each finding determines the next specialist | Transfer one active assignment between peers. | Confirm ownership. Stop if the same owner receives the same revision again without new evidence. |
| Groups can verify intermediate products locally | Let each group check its own artifacts. | The root verifies the combinations that cross group boundaries, including rollback. |

Decide what to send across each boundary. Give a specialist the smallest instruction and evidence that preserve its decision. Use a versioned artifact for large inputs or exact output. Share a longer history when the sequence itself matters, after checking the worker's access. A reviewer testing an independent hypothesis may need the raw observation without the other worker's conclusion. Try the [context and hierarchy examples](references/frameworks.md) if the coordinator is doing most of the work again.

## Test the handoff at the receiving end

Suppose a writer and reader must exchange a new event. Freeze one shared fixture before dividing the code. Give each worker the contract and its own source and tests. Only the coordinator can change the shared fixture.

```yaml
task: inspect-writer
worker: writer
revision: v3
attempt: 1
max_attempts: 2
reads: [writer, contract-v3]
writes: [private-sample]
return: serialized event for order O7, test result, unresolved fields
stop: return a gap if the v3 fixture is missing
```

Have the coordinator issue a unique task ID and positive integer attempt. Verify the sender on the authenticated channel and match the task, revision and open attempt before checking the reply. Feed the original bytes to the reader. Compare decoded fields with the fixture. The sample for this assignment is

```json
{"schema":"v3","event":"order-created","id":"O7"}
```

A failed check on the current attempt consumes that attempt. A timeout can also close it. After either event, ignore late replies and retry within the limit. The [offline checker](scripts/coordination.py) exercises this rule for read-only work. Try the [timeout example](references/frameworks.md#supervisor-example) and inspect the accepted artifact.

If the writer emits v2 under a v3 assignment, repair the writer. If the shared fixture changes, reopen every dependent check. Keep unrelated results.

Keep the original artifact alongside the coordinator's summary. A summary saying “all required fields are present” cannot reveal whether the writer omitted a field or encoded it as null. If two workers disagree, rerun the deciding check on the same input revision. If both inherited a faulty fixture, consult an independent consumer or leave the contract disputed.

For a write, have the recipient accept the assignment and the controller transfer ownership atomically. Reject writes from the old owner at the destination. After a timeout, verify ownership and any outstanding effects before retrying. A stale reply can be discarded even when its write has already committed.

## Price the split

Reserve enough of the shared budget for integration and verification. For a parallel phase, estimate elapsed time from setup plus the slowest branch including queue delay plus final review. Sum costs across **all** branches, retries and synthesis. [Anthropic reported much higher token use](https://www.anthropic.com/research/multi-agent-research-system) for its research team than for chat. Measure the comparison that matters for this workload.

Put one incorrect intermediate result into a disposable trial. Count the descendants that reuse it before anyone checks the source. Repeat with a verifier at the first shared dependency. If the verifier adds delay without containing the error, move the check or keep a single owner. [Kim et al.](https://arxiv.org/abs/2512.08296) report different error propagation across coordination designs. Their study supplies no universal worker count.

Compare one agent, isolated workers in sequence and the same workers in parallel with the same tools, cases and total resource ceiling. The sequential arm helps distinguish context isolation from concurrency. Count missed dependencies, duplicate evidence and time to a verified answer. Try the [failure drills](references/frameworks.md) before scaling a swarm.
