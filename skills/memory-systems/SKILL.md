---
name: memory-systems
description: "Design and test cross-session memory for changing preferences, entities and relationships. Choose a retrieval method, handle late corrections and verify what survives deletion."
---

# Define the questions a memory store must answer

Write a small set of queries with the authorized account, subject, expected source and acceptable answer. Include a changed fact, an ambiguous name, a question with no evidence and a better-looking match in another account. Preserve the account boundary through candidate selection, joins, reranking and fallback.

## Separate when a fact applied from when it arrived

On Friday a workspace recorded west as its default region. A change to east took effect Monday. The store received it Wednesday.

| Source | Value | Effective from | Recorded on |
| --- | --- | --- | --- |
| Policy A | west | Friday | Friday |
| Change B, supersedes A | east | Monday | Wednesday |

- **What applied on Tuesday, given Wednesday's records?** East, from B.
- **What would the assistant have reported on Tuesday?** West, from A, assuming A then had no known end.

Filtering only on effective time leaks the later correction into the earlier view. If past versions are unavailable, say that the earlier view cannot be reconstructed.

Store both clocks where this distinction matters. Bind the value to a stable subject ID, property, account, source and record ID. Mark inferences separately. A later import can contradict a fact without having authority to replace it. For single-valued properties, check the expected predecessor and commit the correction atomically. Reject reuse of a record ID with changed content. Confirm persistence before promising future recall.

Run `python3 scripts/memory_store.py` to exercise both queries. The [in-memory example](scripts/memory_store.py) accepts UTC timestamps and an already authorized scope. It rejects changes that reorder the timeline. The [versioned interval example](references/implementation.md#track-two-clocks-when-the-question-requires-it) shows how a historical view survives a correction.

## Choose the retrieval method from observed misses

Start with scoped exact lookup or a file-backed baseline. For each miss, inspect the write receipt, eligible records, retrieved IDs, evidence sent to the model and final answer.

- If the correct record exists under another spelling, test alias expansion or vector retrieval.
- If the question requires a relationship, try a bounded join. Add graph traversal for paths that the simpler query cannot recover.
- If the correct record reached the model, replay with just that evidence before changing the index.

Before adding a memory writer, compare retrieval from the permitted raw history with retrieval from constructed records at the same read budget. Give a reviewer the best possible passage from each store. A missing correction in the constructed store points to the write path. A correction the reviewer can find but the agent cannot suggests a lookup problem. [Zhou et al.](https://arxiv.org/abs/2610.24671) report both failures on conversational tasks. Charge construction and maintenance separately.

Compare candidates on the [same held-out histories](references/implementation.md), measuring update accuracy, correct abstention, unauthorized disclosures, latency and cost. Distinguish service failure from an empty result. After correction or erasure, invalidate affected summaries, indexes and caches. Repeat the query after restart and verify an unrelated permitted record still works.
