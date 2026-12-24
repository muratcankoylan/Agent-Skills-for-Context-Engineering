---
name: retrieval-diagnostics
description: "Diagnose incomplete evidence in a RAG pipeline. Trace multi-hop support through access checks, indexing, retrieval, packing and the final model input."
---

# Find where an answer lost its support

Pick one decision from a failed run and one similar decision that succeeded. Pin the question, reader permissions, corpus revision and actual request seen by the model. Keep the answer hidden while identifying which passages could establish it.

## Identify complete ways to answer

Which queue was configured for job J37? Either the job's effective configuration receipt or this chain of records would settle it.

| ID | What the source establishes |
| --- | --- |
| `job` | J37 ran under build B19 for team Blue. |
| `manifest` | B19 defaults to the bulk queue, subject to override table K9. |
| `exception` | K9 assigns Blue to the priority queue. |

The first two records alone leave the queue unresolved. A later receipt for J38 cannot complete the chain. Give each qualifying passage a stable ID tied to its revision. A citation, a search hit or a truncated row that omits the value does not count as the passage.

## Follow each path into the request

From the skill directory, run the [offline audit](scripts/audit_retrieval.py) on synthetic traces.

```sh
python3 scripts/audit_retrieval.py --example | python3 scripts/audit_retrieval.py -
```

The first trace retrieves all three passages. Packing drops `exception`. An independent grader still marked the answer correct. Report the outcome and missing support separately. In the second trace the packing log is unavailable, so either packing or rendering could have lost the exception. In the third the receipt reaches the model intact and the answer is wrong.

For your own logs, map observations to the [trace format](references/trace-format.md) and run `python3 scripts/audit_retrieval.py trace.jsonl`. Keep protected material in the authorized evaluation environment. Stop on a scope violation. Never broaden access to make a test pass.

## Change only the implicated step

| First gap | Next check |
| --- | --- |
| Source or permission filter | Verify the snapshot and scope. If no permitted path exists, report the unanswered part. |
| Index | Inspect the missing span across ingestion, chunk boundaries and refreshes. |
| Retrieval | Query the missing link using the preceding record's actual key, here `K9` and `Blue`. If this works, compare query planning before replacing the index. |
| Packing or rendering | Restore the exception in place of an equal-sized distractor. Check the serialized request after truncation. |
| Intact path, wrong answer | Recheck the labels and conflicting records. Give the same reader the verified evidence alone and inspect the resulting decision. |

Return the first supported loss, the affected IDs, the smallest proposed repair and a test that could disprove it. In a replay without the receipt, change only Blue's override. Then withhold the table. The answer should track the changed value and remain unresolved when both paths fail. Keep an unaffected job as a control.
