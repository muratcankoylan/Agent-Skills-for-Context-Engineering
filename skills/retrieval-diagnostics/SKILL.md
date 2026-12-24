---
name: retrieval-diagnostics
description: "Diagnose incomplete evidence in a RAG pipeline. Trace multi-hop support through access checks, indexing, retrieval, packing and the final model input."
---

# Find where an answer lost its support

Choose a failed decision and a comparable success. Pin the question, corpus revision, reader permissions and request the model actually received. Identify the evidence that could settle the question before inspecting the model’s answer. Grade the answer separately.

## Describe each sufficient path

For “Which queue was configured for job J37?”, a verified effective configuration receipt could stand alone. Without it, the reader needs all three records below.

| Passage ID | What it establishes |
| --- | --- |
| `job` | J37 ran under build B19 for team Blue. |
| `manifest` | B19 defaults to the bulk queue, subject to override table K9. |
| `exception` | K9 assigns Blue to the priority queue. |

Represent the alternatives as `[["job","manifest","exception"],["receipt"]]`. Count a passage only when its meaning survives. The K9 heading without Blue's row, a citation without the value or a later receipt for J38 cannot establish the queue. Verify the subject and revision of each passage. A single intact path can suffice, provided conflicting records have been resolved.

## Follow the evidence through one pass

Record the source, eligible set, reader's index view, retrieved passages, packed context and final serialized request. Use `null` for an unobserved stage and `[]` for an observed empty set. Keep restricted evidence in an authorized environment. Stop using affected output if an ineligible passage appears downstream, even if the answer is correct.

Run the [offline audit](scripts/audit_retrieval.py) from this directory on three synthetic traces.

```sh
python3 scripts/audit_retrieval.py --example | python3 scripts/audit_retrieval.py -
```

| Case | What can be concluded |
| --- | --- |
| `lost-exception` | Retrieval lost the receipt but kept the full chain. Packing dropped the exception, removing the last sufficient path. The grader still marked the answer correct. |
| `missing-log` | Retrieval retained the chain and the final request lacks the exception. The packing log is unavailable. Report the interval from retrieval to rendering. |
| `direct-proof` | The receipt reached the reader intact. The answer is wrong. Inspect the labels, competing records and reader behavior. |

Map your observations to the [trace format](references/trace-format.md) and run `python3 scripts/audit_retrieval.py trace.jsonl`. A new ID after retrieval can signal another search or a logging mismatch. Trace each branch and [inspect the merge](references/trace-format.md#separate-search-from-assembly) before attributing a loss. Two workers can hold different parts of a proof that no one sees together.

## Test the suspected cause

| First gap | Test |
| --- | --- |
| Source or eligibility | Check the snapshot and access decision. If no permitted path exists, leave the question open. Keep permissions fixed. |
| Index | Inspect the missing span across ingestion, chunk boundaries and refreshes. |
| Retrieval | Query the missing link with the key from the preceding record, here K9 and Blue. If that succeeds, compare query planning before rebuilding the index. |
| Packing or rendering | Replace an equal-sized distractor with the exception. Inspect the serialized request after truncation. |
| Complete support, wrong answer | Give the same reader the reviewed evidence alone. Check whether the error persists. |

Report the earliest supported loss, affected IDs and a repair that the replay could disprove. Withhold the receipt and change only Blue's override in a test copy. The answer should follow the changed value. Remove the override table too and expect uncertainty. Keep one unaffected job as a control.
