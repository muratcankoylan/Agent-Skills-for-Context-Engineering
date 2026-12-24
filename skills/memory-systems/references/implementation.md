# Memory implementation and evaluation

## Make the question executable

For each critical query, record the authorized subject, requested property or relationship, effective time, knowledge cutoff, expected evidence IDs and acceptable answer or reason to abstain. Hold out complete conversations or entities when fitting retrieval settings so paraphrases of the same fact do not leak into evaluation.

| Observed problem | Smallest change to test | Control |
| --- | --- | --- |
| Known identifier misses | Normalize IDs and scope keys, then test exact lookup | Original lookup |
| Alternate wording misses | Add lexical synonyms or vector candidates in the allowed scope | Same reader with exact candidates |
| Correct item falls below cutoff | Rerank or diversify by entity and time | Same candidate pool and output budget |
| Query needs an intermediate relationship | Add a bounded join or explicit traversal | Direct retrieval |
| Old facts survive correction | Add effective and recorded time intervals | Current-value view |
| Reader ignores the right record | Shorten competing context and cite record IDs | Same reader given only adjudicated evidence |

Use observed failure counts to choose the next experiment. If exact lookup answers the held-out questions and meets operating requirements, retain it.

## Track two clocks when the question requires it

An effective interval describes when a fact applied. A recorded interval describes when a particular version was visible in the store. Use a consistent timezone and half-open intervals including the start and excluding the end. Distinguish open-ended from unknown dates.

For the region example, let Friday of the previous week be the first recording of A. The update arriving Wednesday changes the store's understanding of Monday.

| Record | Region | Effective interval | Recorded interval |
| --- | --- | --- | --- |
| A0 | west | before Monday onward, no known end | previous Friday up to Wednesday |
| A1 | west | same start up to Monday | Wednesday onward |
| B | east | Monday onward | Wednesday onward |

For “as of Tuesday, what was then known?”, select versions visible on Tuesday before applying Tuesday's effective-time filter. That yields A0. For “what applied Tuesday, given today's records?”, use today's recorded view and Tuesday's effective time. That yields B.

Treat corrections to a single-valued property as one update. Close the previous recorded interval and publish the replacement versions atomically. Reject a repeated ingestion ID with a mismatched payload. Preserve competing sources when neither has authority to supersede the other. If a record must be erased, remove or invalidate derived access paths as required, then test retrieval again.

## Compare frameworks without relying on a leaderboard

For candidates such as Mem0, Letta, Zep or Cognee, pin the exact version, model, prompts, enabled tools and storage configuration. Verify whether the candidate can:

- Restrict vector candidates, graph edges, summaries and logs to the authorized scope.
- Return evidence IDs, explain a correction and reconstruct the required historical view.
- Export records, apply retention rules and confirm deletion in downstream indexes.
- Meet ingestion, read latency and cost targets on the same task mix.

Run identical histories through each candidate and a simple baseline. Keep the reader and prompt budget fixed for retrieval comparisons. If the product couples the reader and storage, report the comparison as end-to-end. [Letta's filesystem study](https://www.letta.com/blog/benchmarking-ai-agent-memory/) illustrates why a file-backed baseline is worth including. Its comparison to external scores cannot isolate the storage mechanism.

## Choose tests

- [LoCoMo](https://arxiv.org/abs/2402.17753) covers long conversations, question answering and event summarization. Use its event histories to exercise recall across sessions.
- [LongMemEval](https://arxiv.org/abs/2410.10813) separates extraction, cross-session reasoning, temporal reasoning, updates and abstention. Keep these outcomes separate in reports.
- Add local cases for two subjects with the same name, an out-of-order correction, an unavailable store and an erased source that still appears in a summary. Test after cache refresh and restart. Check that other permitted records still work.

Record accepted writes, expected and retrieved source IDs, evidence delivered to the reader, answer support, correct abstentions and out-of-scope disclosures. Inspect withheld records only in a separate authorized evaluation environment. Report retrieval and answer failures separately.

## Exercise the Python example

Run `python3 scripts/memory_store.py` from the skill directory. The example replaces the earlier NumPy vector and graph prototypes with exact lookup. It stores only in-process, single-writer state. Use an independently authorized scope and synthetic records.

- Call `FactStore.record(fact)` with a `Fact` containing scope, subject, field, value, record ID, source, effective start and recording time. Both timestamps use UTC. Replaying the same record is harmless. A reused ID with different content in the same scope fails.
- For a change, set `supersedes` to the current record ID for that subject and field. The new recording time must advance. Its effective start may match or follow the previous start. This constrained example rejects insertions that would reorder the timeline.
- Call `read_at(scope, subject, field, effective_at=..., known_at=...)` to select the last version both effective and visible by the specified cutoffs. The result includes the original source. No eligible record returns `None`.
- Call `forget(scope, subject)` to remove all versions of every field for that subject from this store. Copies already returned to callers remain outside its control. A production deletion test must also exercise downstream stores.
