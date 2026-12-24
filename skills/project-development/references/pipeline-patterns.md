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

### Reproduce a partial batch and recover it

Run the following with Python from the skill's `scripts/` directory. All outputs live in a disposable directory. The first pass hides one response to simulate interruption. The parser silently skips the missing item. The caller catches the incomplete batch by reconciling IDs before publishing.

```python
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import pipeline_template as pipeline

original = Path.cwd()
with TemporaryDirectory() as workspace:
    os.chdir(workspace)
    try:
        batch = "resume"
        items = pipeline.stage_acquire(batch, limit=2)
        expected = {item.name for item in items}
        assert len(expected) == 2
        pipeline.stage_prepare(batch)
        pipeline.stage_process(batch, max_workers=1)
        lost = items[0] / "response.md"
        lost.rename(lost.with_suffix(".unavailable"))
        partial = pipeline.stage_parse(batch)
        assert [row["id"] for row in partial] == [items[1].name]
        assert expected - {row["id"] for row in partial} == {items[0].name}

        retried = pipeline.stage_process(batch, max_workers=1)
        assert [(item, error) for item, _, error in retried] == [(items[0].name, None)]
        complete = pipeline.stage_parse(batch)
        assert sorted(row["id"] for row in complete) == sorted(expected)
        assert all(not row["parse_errors"] for row in complete)
        assert all((row["score"], row["confidence"]) == (7, "medium") for row in complete)
        report = pipeline.stage_render(batch)
        assert report.is_file()
        again = pipeline.stage_process(batch)
        assert again == []
    finally:
        os.chdir(original)
```

The hidden response stands in for a missing **local, deterministic** artifact. The demo can regenerate it safely. If a billable remote operation may have completed, check the original operation first. The report above verifies file production only. The parser and renderer have no independent knowledge of whether the generated claims are true.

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

## Isolate a model migration

Save the existing consumer checks and a sample of versioned inputs before replacing the model. Keep tasks, tool access, total cost ceiling and expected decisions fixed. First replay the saved responses through the new adapter to detect format regressions. Then compare fresh calls from the two models. An adapter replay cannot reveal a new model's decision errors.

Separate stricter checks from optional hints. Remove one routing hint or formatting instruction per trial and inspect the same difficult examples. Keep the constraints that protect permissions, data integrity and required outputs. If an optional hint sends a withdrawn complaint to the refund queue, remove or revise it before scaling. Repeat the comparison on unseen cases.

## Validate an item before aggregation

For the invoice example, require an allowed label, a source revision and a locator into the original note, or an explicit request for review. A synthetic accepted candidate might contain these fields.

```json
{"item_id":"inv_07","revision":"r4","label":"duplicate_charge","evidence":{"line":3,"text":"Charged twice for delivery"}}
```

Verify that the locator and text match the authorized revision and that the evidence supports the label. Reject duplicate keys, wrong types and invalid values. Keep missing evidence visible.

The offline demo uses a separate Markdown format with a summary, a bullet list of key points, a score section and reasoning. Only the score section supplies the rating and confidence. Replace `Rating: 7` with `Rating: 97` in a disposable response and rerun `parse`. The command exits unsuccessfully. The diagnostic row in `all_results.json` keeps the item ID, records `parse_errors` and has no usable score. Repeating a rating is also an error, even when both values match. A missing response has no row, so check both the ID set and the errors. Restore the valid response, parse and render again before reading the report.

Reconcile all acquired IDs against accepted, rejected, pending and failed records. Flag overlap, missing IDs and unexpected rows. For example, if the input manifest has A, B and C, an output of A, B and B passes a count check. Even A, B, B and C passes a set check. Compare multiplicity for each input ID and revision before aggregating. When a report permits partial results, show the coverage and omitted cases. Treat source and model text as untrusted when rendering.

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

### Check the next admission

Track request rate, token rate, concurrent calls and spend independently. Long prompts can exhaust a token allowance even when the worker queue has empty slots. For a shared service, charge all workers and retries to the same limits.

1. Before dispatch, bound the request size including tool definitions, allowed output, follow-up calls and applicable charges. If the bound is unknown, reduce the operation to a bounded one or stop for a budget decision.
2. Atomically check available rate allowances, a free slot and unreserved funds. Reserve before sending. A process-local sleep in each worker cannot enforce a shared limit.
3. On completion, record actual usage and reconcile the reservation. Keep disputed charges visible. On throttling, respect the service's retry guidance, spread retries in time and recheck the deadline and shared limits. If retrying cannot finish in time, persist the item as unresolved.

For an illustrative cap of 20 cost units, 11 already spent and 6 reserved for calls still running, only 3 remain. A new call bounded at 4 must wait even if a worker is free. When an existing reservation of 3 settles at 2, the balance becomes 20 minus 13 spent minus 3 reserved, leaving 4. This permits one such call if the other limits also allow it.
