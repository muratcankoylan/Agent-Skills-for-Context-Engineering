---
name: multi-agent-patterns
description: "Decide whether to split work among agents. Choose a supervisor, peer handoffs or a hierarchy, then define what each worker can see, change and return for verification."
---

# Draw the dependencies before assigning workers

Start at the final check. Work backward to the artifacts it needs, who can write them and which inputs must agree. Split a branch when it can finish against a fixed input or needs an isolated context. Keep edits with one owner while each result changes the next worker's assumptions.

| Dependency | Coordination |
| --- | --- |
| Independent searches feed one answer | A supervisor assigns distinct questions and verifies evidence at synthesis. |
| Each finding determines the next specialist | Transfer one active assignment between peers. Stop a cycle that returns to the same owner and revision without new evidence. |
| Groups can check their own intermediate products | Give each group a reviewer. Pass the underlying artifacts and unresolved findings up the hierarchy. |

## Make the handoff testable

Suppose a writer and reader must exchange a new event. Freeze one shared fixture before dividing the code. Give each worker the contract and its own source and tests. Only the coordinator can change the shared fixture.

```yaml
task: inspect-writer
revision: v3
attempt: 1
reads: [writer, contract-v3]
writes: [private-sample]
return: serialized event for order O7, test result, unresolved fields
stop: return a gap if the v3 fixture is missing
```

Check the sender against the authenticated assignment. Match task, revision and open attempt before consuming a reply. A success flag cannot satisfy the contract. Feed the actual serialized sample to the reader and check the decoded record against the fixture.

```json
{"schema":"v3","event":"order-created","id":"O7"}
```

If the writer emits v2, rerun the writer within its retry limit. If the contract changes, invalidate both dependent results. Keep unrelated work. The [offline handoff checker](scripts/coordination.py) demonstrates a rejected reply, late delivery, a verified retry and escalation for a missing reader. It handles read-only work in memory.

For a write, have the recipient accept the assignment and the controller transfer ownership atomically. Reject writes from the old owner at the destination. After a timeout, verify ownership and any outstanding effects before retrying. A stale reply can be discarded even when its write has already committed.

## Price the split

Reserve enough of the shared budget for integration and verification. For a parallel phase, estimate elapsed time from setup plus the slowest branch including queue delay plus final review. Sum costs across **all** branches, retries and synthesis. [Anthropic reported much higher token use](https://www.anthropic.com/research/multi-agent-research-system) for its research team than for chat. Measure the comparison that matters for this workload.

Put one incorrect intermediate result into a disposable trial. Count the descendants that reuse it before anyone checks the source. Repeat with a verifier at the first shared dependency. If the verifier adds delay without containing the error, move the check or keep a single owner. [Kim et al.](https://arxiv.org/abs/2512.08296) report different error propagation across coordination designs. Their study supplies no universal worker count.

Compare one agent, isolated workers in sequence and the same workers in parallel with the same tools, cases and total resource ceiling. The sequential arm helps distinguish context isolation from concurrency. Count missed dependencies, duplicate evidence and time to a verified answer. Try the [failure drills](references/frameworks.md) before scaling a swarm.
