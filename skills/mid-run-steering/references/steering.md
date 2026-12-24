# Replay a correction

The [planner](../scripts/replan.py) answers one question about work assigned under the old request. What can still be used for the new request? It reads a single snapshot, returns a recommendation per item and performs no writes or network calls. It assumes an operator or trusted controller has interpreted the update and inspected the work.

## Prepare a snapshot

Run from the skill directory with Python 3.9 or newer. `--example` prints an editable sample to standard output. Pass the path to a local JSON file to check a different snapshot.

```sh
python3 scripts/replan.py --example
python3 scripts/replan.py snapshot.json
```

This smaller case changes only the audience. A notification may already have been dispatched.

```json
{
  "revision": "r3",
  "cancelled": false,
  "inputs": {"records": "same", "audience": "changed"},
  "work": {
    "table": {"state": "done", "needs": ["records"]},
    "render": {"state": "active", "needs": ["table"]},
    "notify": {"state": "sent", "needs": ["table", "audience"]},
    "announce": {"state": "pending", "needs": ["render", "audience"]}
  }
}
```

```json
{"revision":"r3","decisions":{"table":"reuse","render":"continue","notify":"reconcile","announce":"stop"}}
```

Use one ID per distinct attempt. `revision` identifies the updated plan. Discard the recommendations if the plan or observations change. `cancelled` is true only for a full stop. Represent a narrower withdrawal as a changed input.

For each input, use `same` when its earlier use remains valid, `changed` when the new request supersedes it, and `unknown` when applicability is unresolved. Include new requirements in the `needs` of every item they constrain. To represent incomplete lineage, add a dependency marked `unknown`. Missing edges cannot be detected automatically.

## Interpret a decision

| State at inspection | All inputs valid | Any unresolved, none changed | Changed or cancelled |
| --- | --- | --- | --- |
| `done`, verified result | reuse | hold | invalidate |
| `active`, unfinished read-only work | continue | hold | stop |
| `pending`, write known to be unsent | recheck | hold | stop |
| `sent`, possible or outstanding dispatch | reconcile | reconcile | reconcile |
| `committed`, effect verified at destination | record | flag | flag |

Changes propagate through every dependent. An unfinished prerequisite blocks reuse even if its inputs are valid. Only a verified result or verified receipt with valid inputs can satisfy a dependency.

- **Reuse** and **continue** assume current access and budget. **Invalidate** excludes an obsolete artifact from the answer. Preserve required audit records under the applicable retention policy.
- **Hold** suspends the branch pending evidence. **Stop** retires the old assignment. Confirm suspension or termination independently.
- **Recheck** requires current authorization, target, ownership and preconditions. No decision grants write access.
- **Reconcile** means checking the destination for the exact original request if permitted. Use this state whenever dispatch cannot be ruled out. A missing receipt cannot prove cancellation.
- **Record** a verified effect without repeating it. **Flag** a committed effect that conflicts or may conflict with the update. Report it separately from any proposed remediation.

The CLI exits 0 after classification, including when work is blocked. Invalid snapshots exit 2. Use unique, nonblank IDs and nonempty dependency lists. The checker rejects duplicate keys, undefined dependencies, cycles and unsupported fields.

## Run a disagreement test

In the smaller case, change `audience` to `same`. The announcement waits for the render. Mark the render `done` and the unsent announcement still requires a fresh check. Change `cancelled` to true. No work can proceed, but the notification remains unresolved. A cancellation that silently drops it loses evidence.

For a runtime test, inject the update on either side of dispatch in a disposable service. Deliver an old worker reply after a new assignment. Repeat the update with the same event ID and then send a different payload with that ID. The controller should apply the first transition once, reject conflicting reuse and preserve any real receipt. Compare with restarting from the revised request under the same remaining budget. Check the final artifact, forbidden effects, unresolved operations and unnecessary recomputation separately.

## Evidence and limits

- [Anthropic's Claude Code observations](https://www.anthropic.com/research/measuring-agent-autonomy) include corrections and redirections during work. The observational data cannot establish which intervention policy works best.
- [Thinking Machines' Inkling Interaction](https://thinkingmachines.ai/news/inkling-interaction/) describes parallel branches returning to a live conversation. [OpenAI's steering guide](https://developers.openai.com/api/docs/guides/steering) distinguishes queued input from execution and explains why earlier tool actions can survive a change. These examples motivate checking relevance again at integration.
- [InterruptBench](https://arxiv.org/abs/2604.00892) tests additions, revisions and retractions in web tasks. Its lower-bound comparison withholds the update while scoring against the final goal. Supply the update to both arms when comparing adaptation policies.
- [Intent-Driven Situation Tracking](https://arxiv.org/abs/2608.15755) separates observed tool facts from changing goals and constraints. Its study uses simulated users and structured extraction from textual tool results.
- [Stop Means Stop](https://arxiv.org/abs/2607.14166v3) reports cases where pausing one branch left a sibling able to act in the framework versions tested. Its proposed enforcement relies on mediating effects. The decision table here is an engineering proposal for planning. It provides no such enforcement.
