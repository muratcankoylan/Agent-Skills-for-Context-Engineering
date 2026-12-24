---
name: project-development
description: "Decide where an LLM belongs in a pipeline. Design structured outputs for downstream consumers, choose restart points and compare quality, recovery cost and throughput against deterministic code."
---

# Test one item through the entire system

Start at the consumer. Which fields or decisions must be correct, how can the consumer check them, and what happens when evidence is missing? Identify the most expensive plausible error. Include it alongside routine cases, an ambiguous input and a long input in the pilot.

| What the pilot reveals | Smallest design to test |
| --- | --- |
| The answer follows from explicit rules and available fields | A parser with validation |
| A bounded judgment is needed for some items | Keep the parser and send only ambiguous items to a model |
| Each observation determines which evidence to collect next | A loop with a tool budget, a terminal check and an unresolved outcome |

Compare against the simplest working baseline on the same cases. If a missing definition explains the failures, supply it before adding tools. The [project case studies](references/case-studies.md) include a text-to-SQL redesign where documentation and tool changes were bundled.

## Specify the record a downstream stage can trust

An invoice importer can reconcile line items in code while a model classifies free-text complaints. Give the model the allowed labels and an explicit abstention. Ask for one record per item so the consumer can validate fields independently of the explanation. For example, include this instruction with the schema.

> Copy the item ID and revision from the input. Choose one of the listed labels. Quote the line supporting it. If no line supports a unique choice, use `needs_review` and set `evidence` to null. Return only the record.

A complaint at line 3 might produce this record.

```json
{"item_id":"inv_07","revision":"r4","label":"duplicate_charge","evidence":{"line":3,"text":"Charged twice for delivery"}}
```

Check types, allowed values, item and revision against the request. Resolve the quoted span against the original note and verify support for the label. This record identifies a complaint. Authorizing a refund would also require independent transaction evidence and permission. Route missing or contradictory evidence to review.

## Choose restart points

Persist per-item state where failure would force expensive work to repeat. Acquire a versioned source, prepare the request, save the response or failure, parse validated records and render the report. A parser fix can reuse the response if it contains the required evidence and access is still valid. A corrected source invalidates dependent results.

Interrupt the pilot after saving a response. Restart, change the report layout and verify that neither step repeats inference. Reconcile acquired IDs with disjoint accepted, rejected, failed and pending sets. A timeout after an external write requires checking its effect before retrying.

The [offline demo](scripts/pipeline_template.py) writes synthetic files under `data/` and `output/`. Run `python3 /path/to/pipeline_template.py all --batch-id sample --limit 2` in a private empty directory with one writer. It uses mock responses and file presence for reuse. For real runs, follow the [stage validation and recovery rules](references/pipeline-patterns.md).

## Make the scale decision

Sum billed usage, retries, tool charges and review costs over every attempt. Divide by accepted items only when at least one passed. Report coverage, critical errors, tail latency and throughput at the proposed concurrency alongside that cost. Limit in-flight calls and total spend separately. Recommend the simplest design meeting the consumer's limits or name the missing measurement that prevents a decision.
