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

## Follow a relationship across sessions

“Where should project P have run on Tuesday?” requires the team that owned P on Tuesday and the default in force for that team. Suppose P belonged to team 7 through Tuesday and transferred to team 8 on Wednesday. Today's owner is a plausible but incorrect first hop.

Try two scoped lookups using the bundled store. Run this synthetic example from the skill directory.

```python
from datetime import datetime, timezone
from scripts.memory_store import Fact, FactStore

friday, monday, tuesday, wednesday = (
    datetime(2026, 5, day, tzinfo=timezone.utc) for day in (1, 4, 5, 6)
)
store = FactStore()
for fact in [
    Fact("blue", "P", "owner", "7", "M", "roster", friday, friday),
    Fact("blue", "P", "owner", "8", "N", "transfer", wednesday, wednesday, "M"),
    Fact("blue", "7", "region", "west", "A", "policy", friday, friday),
    Fact("blue", "7", "region", "east", "B", "change", monday, wednesday, "A"),
    Fact("blue", "8", "region", "south", "C", "policy", friday, friday),
]:
    store.record(fact)

def route(effective, known):
    at = dict(effective_at=effective, known_at=known)
    owner = store.read_at("blue", "P", "owner", **at)
    if owner is None:
        return None
    region = store.read_at("blue", owner.value, "region", **at)
    if region is None:
        return None
    return region.value, owner.record_id, region.record_id

assert route(tuesday, tuesday) == ("west", "M", "A")
assert route(tuesday, wednesday) == ("east", "M", "B")
assert route(wednesday, wednesday) == ("south", "N", "C")
store.forget("blue", "7")
assert route(tuesday, wednesday) is None
assert route(wednesday, wednesday) == ("south", "N", "C")
```

This example assumes permission to read every record in scope. A production traversal needs a permission check at each hop, a limit on depth and returned paths, and a visited set for cycles. Return the evidence for the complete path. If one link is missing or inaccessible, leave the inference unresolved. A related team's default cannot fill the gap.

For free-text questions, compare exact candidates with the union of lexical and semantic candidates from the same eligible records. Deduplicate by record ID, preserve time and source labels, then rerank within the reader's budget. Inspect both the candidate list and final selection. A correct candidate lost at reranking calls for a different repair from one absent at retrieval. Compare with each channel alone before keeping the extra index.

## Change an embedding index without mixing representations

Pin the embedding model, revision, preprocessing and distance function for each index generation. Equal vector dimensions alone cannot establish that two encoders share a coordinate system. Compare a sample of known records with queries encoded for that same generation before blaming absent results on memory loss.

Build the new generation from a permitted snapshot. Apply later corrections, erasures and permission changes before serving it. Run both generations on held-out histories with matching query encoders, scope filters and result budgets. Inspect which source IDs each adds and loses. Switch the query encoder and index together. On rollback, check that the older generation has processed every intervening removal. If it has fallen behind, use an authorized primary lookup until it catches up.

## Consolidate without losing corrections

Start with a demonstrated failure, such as repeated imports crowding the current source out of the result page. Distinguish an identical ingestion replay, independent corroboration and a correction. Collapse duplicates for display. Retain independent evidence IDs and their scope. Apply supersession only when the new record can override the old one.

Build a candidate summary from a fixed snapshot. Record the source IDs and version it covers. Before publishing, check for intervening writes, erasures and permission changes. Reject the stale summary if any affect its contents. After a source change, prevent reads through stale derived records while rebuilding them. If an index is unavailable, try an authorized primary lookup or return an explicit availability failure.

Replay the history above after consolidation. A summary that only says “P uses south” fails both Tuesday questions. A summary that retains team 7's region after erasure fails the deletion check. Test a delayed ingestion retry too. The in-memory example forgets even its write IDs, so prevent old events from recreating erased facts at the ingestion boundary.

## Compare frameworks without relying on a leaderboard

For candidates such as Mem0, Letta, Zep or Cognee, pin the exact version, model, prompts, enabled tools and storage configuration. Check these properties in the proposed configuration.

- Vector candidates, graph edges, summaries and logs stay within the authorized scope.
- A reader can recover evidence IDs, explain a correction and reconstruct the historical view.
- Operators can export records, apply retention rules and confirm deletion in downstream indexes.
- Ingestion, read latency and cost meet requirements on the same task mix.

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
