---
name: project-development
description: "Decide where an LLM belongs in a pipeline. Design structured outputs for downstream consumers, choose restart points and compare quality, recovery cost and throughput against deterministic code."
---

# Decide where a model earns its place in a pipeline

Start with the person or service that consumes the result. Identify the costliest plausible error, the evidence needed to detect it and the fallback when a decision cannot be verified. Choose a representative item, a near miss, an ambiguous input and a long input for a manual pilot. Reserve separate cases for deciding whether to scale.

| What determines the next action? | First design to test |
| --- | --- |
| Explicit rules over available fields | A parser and deterministic checks |
| A bounded judgment for a subset of items | Apply the rules first and send ambiguous items to a model |
| Each observation changes which evidence to seek | A loop with a tool budget, a terminal check and an unresolved outcome |

Walk one permitted item through the simplest baseline and proposed model request. Save the input, expected decision, raw answer and downstream result. If a reviewer lacks evidence to establish the answer, fix access or narrow the question. If the answer is correct but the consumer rejects its shape, repair the interface. Test a missing definition before adding another tool. The [project cases](references/case-studies.md) illustrate how simultaneous changes to documentation and tooling obscure the cause of an improvement.

## Give the consumer a decision it can check

An invoice importer can reconcile amounts in code and ask a model to classify free-text complaints. Supply the allowed labels, an abstention and a schema. A useful instruction is

> Copy the item ID and revision from the input. Choose one of the listed labels. Quote the line supporting it. If no line supports a unique choice, use `needs_review` and set `evidence` to null. Return only the record.

A complaint at line 3 might yield

```json
{"item_id":"inv_07","revision":"r4","label":"duplicate_charge","evidence":{"line":3,"text":"Charged twice for delivery"}}
```

Validate the types, allowed values, item and revision against the request. Resolve the quote in the original note. This example identifies a complaint. Issuing a refund requires independent transaction evidence and permission.

Now try “I thought I was charged twice for delivery, but the second line was a discount.” A quote ending before the comma can pass an exact substring test and reverse the meaning. Verify the assertion against the full note. If the labels cannot represent a withdrawn complaint, abstain. Track unsupported labels separately from syntax errors.

## Restart at the earliest invalid stage

Acquire the versioned source, prepare a request, save the response or failure, parse validated records and render a report. Persist per-item results where failure would force expensive work to repeat. Record which input versions, settings and permissions each stage relied on. A parser fix can usually reuse a complete response. A corrected source invalidates all dependent results.

Interrupt the pilot after saving a response. Resume, then change only the report layout. Neither operation should repeat inference. Reconcile every input ID with exactly one accepted, rejected, failed or pending record. Look for duplicates before comparing sets. After a timeout on an external write, verify its effect before any retry.

The [offline demo](scripts/pipeline_template.py) uses synthetic data and mock responses. From this skill directory, try it in a new disposable directory with a single writer.

```sh
script="$PWD/scripts/pipeline_template.py"
workspace="$(mktemp -d)" && (cd "$workspace" && python3 "$script" all --batch-id sample --limit 2)
```

Inspect `data/sample/all_results.json` and `output/sample/index.html` under `$workspace`. The demo uses file presence for reuse. Try the [partial batch drill](references/pipeline-patterns.md#reproduce-a-partial-batch-and-recover-it) and review the stronger checks required for a real pipeline.

## Decide whether to scale

Sum billed usage, tool charges, retries and review costs over every attempt. Divide by accepted items only if at least one passed. Compare coverage, critical errors, throughput and tail latency at the intended concurrency. Limit in-flight calls and [total spend](references/pipeline-patterns.md#check-the-next-admission) separately.

Recommend the simplest design meeting the consumer's limits. Supply an accepted record and a rejected one, baseline comparison, restart points and conditions that stop new work. If a measurement is missing, explain which decision depends on it.
