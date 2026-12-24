# Design a resumable batch pipeline

Choose stage boundaries where a failure changes what must be retried. For example, an invoice importer can calculate amounts with code, ask a model to classify an ambiguous note, then validate the evidence and render a review queue. Keep the exact arithmetic outside the model call. For other workloads see [project cases](case-studies.md).

## Inspect a local run

The [offline demo](../scripts/pipeline_template.py) writes the following artifacts under a private working directory. It uses synthetic data, fixed responses and illustrative prices. Use one writer and a fresh batch ID when inputs or settings change. Batch and item IDs allow ASCII letters, digits, underscores and hyphens.

```text
data/<batch>/<item>/raw.json
data/<batch>/<item>/prompt.md
data/<batch>/<item>/response.md
data/<batch>/<item>/parsed.json
data/<batch>/all_results.json
output/<batch>/index.html
```

Run through `process`, inspect the mock response, then run `parse` and `render` separately. Rerunning `process` skips existing responses. The demo's `clean` command removes selected intermediate files and the aggregate, leaving the rendered report in place. Treat that report as stale until rebuilt. Do not run cleanup against shared or untrusted storage.

## Decide which artifacts are reusable

File presence alone is a shortcut in the demo. For a real pipeline, record an item ID, stage, input revision, relevant configuration, completion status and validated artifact identity. Write to temporary storage, validate the result, then publish atomically. Give each item one owner or enforce a conditional write when workers can overlap. Recheck access before reuse.

| Change | First stage to revisit | Reason |
| --- | --- | --- |
| Source corrected or permission revoked | Acquire | Refresh evidence or block access to prior material |
| Evidence selection or prompt changed | Prepare | The request may differ even with the same source |
| Model, tool access or sampling configuration changed | Process | A prior response cannot represent this configuration |
| Parser or acceptance rule changed | Parse | Replay the stored response if it contains the required evidence |
| Report layout changed | Render | Reuse validated records if their meaning is unchanged |

Keep authorization and source scope in the reuse decision. A provider serving a cached prefix can still produce a new completion. Application-level reuse requires a matching, complete result.

## Validate an item before aggregation

For the invoice example, require an allowed label, a source revision and a locator into the original note, or an explicit request for review. A synthetic accepted candidate might contain these fields.

```json
{"item_id":"inv_07","revision":"r4","label":"duplicate_charge","evidence":{"line":3,"text":"Charged twice for delivery"}}
```

Verify that the locator and text match the authorized revision and that the evidence supports the label. Reject duplicate keys, wrong types and invalid values. Keep missing evidence visible. A free-text parser that clips out-of-range scores can turn a malformed answer into a plausible result. The demo's forgiving parser is for inspection only.

Reconcile all acquired IDs against accepted, rejected, pending and failed records. Flag overlap, missing IDs and unexpected rows. When a report permits partial results, show the coverage and omitted cases. Treat source and model text as untrusted when rendering.

## Recover by failure class

| Failure | Recovery |
| --- | --- |
| Source missing or permission denied | Stop the affected item and record the unmet prerequisite |
| Temporary read failure | Respect retry guidance within the remaining attempts, time and spend |
| Invalid output | Retain the original response for authorized inspection. Repair the parser or route the item to review |
| Timeout after a write | Consult the original operation status. Stop if the outcome remains unknown |
| Crash after a persisted response | Check the artifact identity and resume parsing when valid |

Keep completion state per item. A single last-completed index loses work when concurrent calls finish out of order. Log stage, opaque item ID, attempt, latency, usage, safe failure category and a protected trace reference. Avoid copying private payloads into progress logs.

## Bound the first live run

Use current billing units and measured usage from a representative pilot. Include long inputs, output limits, retries, cache writes and reads where billed, tool charges and reviewer time. Count each billed quantity once.

```text
attempt cost = sum(billed quantity × matching unit price) + tool charges
batch cost = sum(all attempt costs) + review cost + other fixed costs
cost per accepted item = batch cost / accepted item count
```

If nothing is accepted, report the spend and leave cost per accepted item undefined. If rates or usage are unknown, show the formula and missing inputs. The demo's estimate is unsuitable as a live budget.

Limit in-flight requests and total attempts separately. Reserve enough budget for outstanding calls before admitting new work. Stop admission when the next attempt could exceed the cap. Surface stalled calls and partial results. Compare throughput, tail latency and accepted outcomes under the same resource limits before increasing concurrency.
