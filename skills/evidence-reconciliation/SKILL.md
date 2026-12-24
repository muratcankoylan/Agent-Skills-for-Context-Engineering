---
name: evidence-reconciliation
description: "Resolve conflicting agent reports, documents or tool results. Trace claims to independent observations, check scope and revisions, and identify what the evidence leaves unresolved."
---

# Reconcile conflicting reports

Write down the exact proposition the decision depends on. “What timeout is configured for build B?” and “What stopped request T7?” can have different answers. Split them before comparing sources.

## Trace reports to observations

Follow each citation back to a passage, measurement or execution record. Keep a locator and the original units, revision, population and effective time wherever they could change the answer. Flag a source you cannot inspect. Only a search with known coverage can support a claim of absence.

For a paper, verify the publication and the cited proposition separately. Reopen the table, check its caption, row, column and footnotes, then recompute any conversion. A matching number in the training column cannot establish test performance. [Google DeepMind’s curation workflow](https://deepmind.google/blog/scientific-data-curation-citation-verification-with-google-antigravity/) pairs extracted values with source locations for inspection.

Group summaries and mirrors by the observation they derive from. Two analyses of one dataset may offer different explanations but still share the same measurement. Keep both explanations. When origins are unclear, say that independence is unknown. A newer repost can carry an obsolete result.

| Record | What it establishes |
| --- | --- |
| Three workers quote two mirrors of release note A, defaults table | One source gives a 30 s default for build A. |
| Trace T7 on build B ends after 30 s | One observed duration. The trace omits the cancellation cause. |
| Effective configuration for B at revision 17 sets `timeout_seconds=45` | The configured timeout at that revision is 45 s. |

Report **45 s for B at revision 17**, citing the effective configuration. Leave T7's cause open and request the cancellation record if it matters. Remove the configuration record and even the configured value becomes unknown. Counting more copies of note A cannot settle either question.

## Decide what survives comparison

Convert units only when the definitions match. For a rate, recover both numerator and denominator before comparing it with another rate. If a source issues a correction, apply it only to the affected records and retain a link to the superseded version.

When comparable observations still disagree, preserve the competing values and the decision each would imply. Check the smallest original record or authorized measurement that could distinguish them. Stop when the alternatives lead to the same action or the investigation reaches its limit. Say which decision, if any, must wait.

For a worked comparison with missing cases, see the [evaluation table and reversal tests](references/conflicts.md).
