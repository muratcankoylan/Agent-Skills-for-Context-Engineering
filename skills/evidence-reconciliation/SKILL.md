---
name: evidence-reconciliation
description: "Resolve conflicting agent reports, documents or tool results. Trace claims to independent observations, check scope and revisions, and identify what the evidence leaves unresolved."
---

# Resolve conflicting reports

State the decision that depends on the answer. Split questions with different truth conditions. “What timeout was configured for build B?” requires the effective setting. “What ended request T7?” requires an event tied to that request. A single elapsed time can settle neither question.

## Trace reports to observations

Follow each claim back to the closest inspectable record. Preserve the source locator, exact scope, revision, units and effective time. Record the publication or retrieval time separately when the question is historical. Mark inaccessible sources explicitly. An empty search supports absence only within the coverage you can establish.

For a research claim, verify the paper and the proposition separately. Reopen the table, read its caption, row, column and footnotes, then reproduce any conversion. The training column cannot establish test performance. [Google DeepMind’s curation workflow](https://deepmind.google/blog/scientific-data-curation-citation-verification-with-google-antigravity/) links extracted values to source locations for inspection.

Group mirrors and summaries by the observation they repeat. Two analyses of one dataset can provide independent interpretations of a shared measurement. Retain both interpretations and identify the common input. When the lineage is unknown, leave independence unresolved.

| Original observation | What it supports |
| --- | --- |
| Release note A, defaults table, quoted by three workers using two mirrors | One source gives a 30 s default for build A. |
| Trace T7 on build B, elapsed time 30 s | One observed duration. The trace omits the cancellation cause. |
| Effective configuration for B, revision 17, `timeout_seconds=45` | The configured timeout at that revision is 45 s. |

A defensible incident note reads “Build B used a 45 s timeout at revision 17 (effective configuration, `timeout_seconds`). T7 ended at 30 s (request trace). Cause unresolved. Check the caller's cancellation event for T7 before changing the server setting.” Remove the configuration record and the setting also becomes unknown.

## Check whether the disagreement is real

- **Different scope.** Match build, population, interval and definition before converting units. Compare a rate only after recovering its numerator and denominator. In the [worked comparison](references/conflicts.md#example-with-shared-origins), excluding abstentions reverses the apparent ranking.
- **Different revisions.** Verify which correction supersedes which records and when it took effect. Keep both locators for historical queries. A newer repost can carry an obsolete result.
- **Different units of work.** Reconcile distinct items and attempts by ID. The [attempt and item example](references/conflicts.md#distinguish-a-contradiction-from-a-change-in-what-was-measured) shows why a dashboard and a billing report can legitimately differ.
- **Same claim, incompatible records.** Preserve both values. Check the smallest original record or authorized measurement that could distinguish them. When the quantity is stochastic, inspect sample sizes and uncertainty before treating variation as a contradiction.

State the action each remaining interpretation would permit. Stop investigating when they support the same action or the investigation reaches its limit. Give the supported conclusion and its locator, any live alternative, what must wait and the observation that would change the decision. Leave unresolved facts explicit even when the action is clear.
