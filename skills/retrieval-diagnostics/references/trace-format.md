# Audit a retrieval trace

Use one row per decision and per retrieval pass. Work from reviewed passages or structured fields in a fixed snapshot. Keep the ID-to-source mapping with the evaluator. The helper consumes opaque labels and makes no network calls.

## Prepare the observations

Give each ID one meaning across the row. For the queue example, `exception` stands for Blue's assignment in table K9 at the revision active for J37. A table heading, a newer assignment and a worker's guess are different observations. If a summary preserves an assertion, check the wording, subject, units and qualifications against the original before counting it.

Record a fixed set of evidence IDs to follow. Include distractors and plausible alternate sources. For each stage list the tracked IDs present there. Use `[]` for an observed empty set and `null` when the observation is unavailable or incomplete. Deduplicate repeated occurrences of an ID. Never combine fragments from different requests into a single model input.

| Field | Meaning |
| --- | --- |
| `case` | Unique ID for this attempt. |
| `support` | Each inner array is a complete way to establish the answer. Any one intact array counts. Use `null` if the required evidence has not been adjudicated. |
| `source` | Tracked IDs in the frozen source material before access filtering. Only a separately authorized evaluator may inspect restricted records. |
| `eligible` | IDs permitted for this reader and request, from an independent access decision. |
| `indexed` | IDs recoverable through this reader's index view. Exclude the physical contents of a shared backend. |
| `retrieved` | IDs returned to the agent's retrieval pipeline before packing. |
| `packed` | IDs retained after selection, reranking, shortening and budget enforcement. |
| `rendered` | IDs verified in the serialized request the model received. Use `null` when only the application's draft is available. |
| `answer` | Independent outcome of `correct`, `incorrect`, `abstained` or `null` for ungraded. Decide separately whether an abstention was warranted. |

All fields are required. For example, save this line as `trace.jsonl`.

```json
{"case":"J37","support":[["job","manifest","exception"],["receipt"]],"source":["job","manifest","exception","receipt"],"eligible":["job","manifest","exception","receipt"],"indexed":["job","manifest","exception","receipt"],"retrieved":["job","manifest","exception"],"packed":["job","manifest"],"rendered":["job","manifest"],"answer":"correct"}
```

Run `python3 scripts/audit_retrieval.py trace.jsonl` from the skill directory. Invalid fields, duplicate keys or repeated cases fail the batch before output. Exit zero means the batch parsed. Inspect each report before acting.

## Interpret the report

1. Check `scope` first. A `violation` means an ID outside the eligible set appeared downstream, even briefly. Stop use of the affected output and review the filter and the trace with the authorized owner. `within` covers observed IDs only. A missing eligibility or downstream snapshot yields `unknown` unless a violation was observed. The audit cannot enforce access.
2. Inspect `added_at`. Each listed snapshot introduced IDs absent from the previous observed snapshot. This can indicate a fallback, a second retrieval or inconsistent logging. Split the paths, then audit each pass and inspect the merged request separately. Any addition makes `first_gap` unknown.
3. Read `coverage` by stage. An intact alternative gives `complete`. If every alternative lacks a member, coverage is `incomplete`. Missing labels or observations give `unknown`. These labels measure annotated support. An unlisted alternative may exist and an intact path can coexist with contradictory material.
4. `first_gap` identifies the first incomplete stage if the preceding stage was complete or if the source itself was incomplete. It is `null` when support reaches the reader intact and `unknown` when the evidence cannot locate the loss. For J37 it is `packed`.
5. `missing` lists lost IDs in support order for permitted paths intact just before that transition. Here `[["exception"], null]` means the chain lost one passage and the receipt was already absent. The entire field is `null` for gaps at source or eligibility, unknown permissions, uncertain boundaries or no loss.

## Reproduce the boundary

Edit a copy of J37 and run each variant separately. Preserve the original trace. For a combined batch assign a new case ID to every variant.

| Change to the example | Expected report | Interpretation |
| --- | --- | --- |
| Set `packed` to `null` | `first_gap="unknown"`, `scope="unknown"` | The lost exception is visible at rendering. The logs cannot distinguish selection from rendering or certify the missing stage. |
| Set `packed` and `rendered` to `[]` | `first_gap="packed"`, `scope="within"` | The first observed empty stage follows complete retrieval. |
| Add `receipt` only to `rendered` | `added_at=["rendered"]`, `first_gap="unknown"` | The request has a sufficient path, but this trace cannot explain how the receipt reached it. |
| Remove `exception` only from `eligible` | `scope="violation"` | A restricted ID appears in the reader's index view and retrieval results. Inspect the permission decision before doing a quality replay. |

Keep changes to evidence separate from answer grading. A historical answer attached to an edited trace records the original decision. To measure the effect on the reader, rerun it and grade the new output.

## Separate search from assembly

Suppose a first search returns the job and manifest. A second search finds the exception. The final answer cites all three. A single row with the second search inserted at the packing stage will flag an addition. Do not edit the logs to make the sets nested.

1. Follow each branch from its own approved inputs to the result it actually returned. Preserve the query, reader, snapshot and passage identities. Incomplete support within a specialized branch can be intentional.
2. At the merge, verify that the final reader can use all three records and that the job, manifest and exception refer to compatible revisions. Inspect the actual inputs to the packer. If the second worker only returned “looks fine,” its copy of the exception never reached this boundary.
3. Compare the packer input, the selected material and the final serialized request. If all three passages reached the packer and the exception fell out at rendering, changing the search ranking is unlikely to help. If the input to the packer was never logged, report the interval of uncertainty.
4. When no index was involved at the merge, leave that observation unknown. Do not invent an index result. A separately logged complete packer input followed by an incomplete output still supports a local diagnosis. Report that observation separately from what the single-pass helper can establish.

For a batch, report counts of complete, incomplete and unobserved support at each stage. Compute a stage's loss fraction over passes known complete immediately before the stage with a known result after it. Keep passes with unknown results visible. Count loss of the last sufficient path once per pass, even when it removes several passages. Separately count correct answers without observed support and wrong answers with complete support. The former warrant an evidence check and the latter a reader test.

## Choose a comparison

Run a fixed reader on the original input, a version with the lost passage restored, and a version with only reviewed support. Include a case where the question omits the intermediate lookup key. Check answer, citations, abstention, latency and total cost. Keep the reviewed paths out of the tested search policy. A replay can isolate a loss even when it cannot price a full rerun.

| Research | Implication and limit |
| --- | --- |
| [Joren et al., ICLR 2025](https://arxiv.org/abs/2411.06037) distinguish relevant passages from sufficient context. | Their semantic ratings can disagree with answer correctness. This script checks IDs supplied by a reviewer and cannot rate entailment. |
| [Liao et al., July 2026](https://arxiv.org/html/2607.17108v1) compare retrieval windows with source passages and annotated evidence on multi-hop QA tasks. | Measure complete support alongside answer quality. Their readers were adapted to different input formats. Ordering effects need a separate test on the deployed reader. |
| [Wei et al., October 2026](https://arxiv.org/html/2610.21184v1) track unresolved subquestions with the retriever held fixed. | Recovering more evidence on MuSiQue left premature decisions and abstentions. Check how the agent uses each newly retrieved record. |
| [Zhou et al., October 2026](https://arxiv.org/html/2610.24671v1) compare constructed memories and raw conversation retrieval. | Compare original and indexed histories at matched budgets before adding a new memory layer. Their conversational tasks leave coding workflows open. |
| [Kumar et al., December 2026](https://arxiv.org/html/2612.35738v1) vary evidence supplied to fixed readers. | Questions naming every required entity can hide search failures. Their study uses bounded QA corpora and readers that also participate in judging. Validate the contrast on local traces. |

The 2026 studies are preprints. The stage definitions and reporting rules here are engineering choices for replaying recorded requests.
