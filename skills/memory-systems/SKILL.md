---
name: memory-systems
description: "Design and test cross-session memory for changing preferences, entities and relationships. Choose a retrieval method, handle late corrections and verify what survives deletion."
---

# Design memory from the questions it must answer

Start with a handful of queries and the records that justify each answer. Pin the account, subject, property, effective time and what the store could know at the requested cutoff. Include a changed fact, an ambiguous name, a question with no evidence and a stronger-looking match from another account. Preserve access boundaries through filtering, joins, reranking and fallback.

## Decide whether to write

Keep temporary calculations in working state. Retain an event if a later worker needs to reconstruct what happened. Derive a reusable preference only when the source, scope and permitted lifetime are clear. “Use east for this build” can explain a deployment while the team's default stays west.

Store a stable subject ID separately from the display name. Resolve two teams with the same name before reading or writing a preference. If the account and project still leave multiple matches, ask for the missing discriminator. Similarity cannot determine ownership.

Keep source and record IDs with each value. Label inferences. An imported note that quotes a policy and the policy itself provide a single observation. [Track their dependency](references/implementation.md#consolidate-without-losing-corrections) so the note can be invalidated when the policy changes.

## Answer a historical question under two clocks

A workspace recorded west as its default on Friday. A change to east took effect Monday but reached the store on Wednesday. Which region applied on Tuesday?

| Knowledge available | Answer for Tuesday | Evidence |
| --- | --- | --- |
| Through Tuesday | west | Policy A had no known end. |
| Through Wednesday | east | Change B superseded A effective Monday. |
| Through Thursday, after a duplicate of Friday's policy arrives | east | The duplicate adds no authority to reverse B. |

Select records visible at the knowledge cutoff, then check when each applied. Filtering only by effective time leaks Wednesday's correction into Tuesday's view. If earlier versions are unavailable, report that the historical view cannot be reconstructed. For a project that changed owners, use both clocks on [every relationship in the path](references/implementation.md#follow-a-relationship-across-sessions).

For a single-valued property, validate the predecessor and publish the correction atomically. Reject a repeated record ID with changed content. Confirm persistence before promising future recall. Run `python3 scripts/memory_store.py` for a [single-writer example](scripts/memory_store.py) using UTC and an already authorized scope. This in-memory example rejects updates that reorder the timeline. The [interval representation](references/implementation.md#track-two-clocks-when-the-question-requires-it) preserves earlier views.

## Choose the retrieval method from observed misses

Start with scoped exact lookup or a file-backed baseline. Trace one failure from the write receipt to eligible records, retrieved IDs, evidence delivered and final answer.

- If construction dropped a correction, repair extraction or consolidation. Compare the best available passage from permitted raw history with the best stored record.
- If an alternate spelling hides the record, test aliases or vector candidates. If a relationship is missing, try a bounded join before adding general graph traversal.
- If the correct record reached the model, replay with just that evidence. A reader failure can survive an index replacement.

[Zhou et al.](https://arxiv.org/abs/2610.24671) report construction and retrieval failures on conversational tasks. Compare raw history and derived records on the [same held-out queries](references/implementation.md) with the same read budget. Charge construction and maintenance separately. Measure update accuracy, correct abstentions, unauthorized disclosures, latency and cost.

Distinguish an empty result from an unavailable store. After correction or erasure, invalidate affected summaries, indexes and caches. Retry a delayed import, restart the reader and check both the changed record and an unrelated permitted one.
