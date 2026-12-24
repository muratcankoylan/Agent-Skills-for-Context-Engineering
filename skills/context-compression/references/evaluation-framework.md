# Evaluate continuity after compaction

Start with a checkpoint before compression and an independently verified continuation. Make sure a fresh reader can actually perform the next operation in an isolated copy. A recall quiz alone can miss a consequential omission.

## Hand off a migration in stages

Suppose an agent must migrate many importers to a new client. The full search results would displace the code it needs to change.

1. **Exploration to plan.** Read one known migration and one importer that differs. Record which symbols changed, where callers depend on their old behavior, and how to reopen the evidence. For example, `client.send` now returns a receipt. A batch importer needs the receipt ID for recovery. A preview importer must still issue no write. A successful batch migration provides no evidence about preview mode.
2. **Plan to patch.** Keep the old and new call signatures, a concrete input and expected output for each branch, and the unresolved callers. Replace directory listings with the query, snapshot and covered paths. A query that excluded generated clients leaves their status unknown. Verify the selected files still match the plan before using it.
3. **Patch to verification.** Compare the changed symbols with the actual diff. Retain failed checks, their exact inputs and the revision tested. If preview now calls `send`, the successor needs a failing no-write test and a fix, even if the batch recovery test passed. Keep the two results separate.

For a continuously growing conversation, keep a recent suffix of complete exchanges and advance the cut when the next bounded exchange no longer fits. Verify that the summary, retained suffix, restored instructions, tools and reply reserve fit together. When only a single large listing dominates, a recoverable reference to that listing may leave the decisions intact without a full rewrite.

## Check a second merge

An earlier note covers events through e12. A later span e13–e17 contains a staging exception and a revert. Event e18 remains visible in the conversation. Record the span identity outside the prose. Run the example from the skill directory.

```python
from scripts.compression_evaluator import StructuredSummarizer, Probe, ProbeType, evaluate_compression_quality

note = StructuredSummarizer()
note.update_from_span({
    "limits": {"prod": "10s", "stage": "10s"},
    "artifacts": {"client": "r16 timeout edit, test T8 passed"},
})
delta = {
    "limits": {"stage": "30s during staging test"},
    "artifacts": {"client": "r17 reverted timeout edit, changed retries. T8 covers r16 only."},
}
snapshot = note.update_from_span(delta)
assert note.update_from_span(delta) == snapshot
assert note.sections["limits"]["prod"] == "10s"

probes = [Probe(ProbeType.RECALL, "Production limit?", "10s"),
          Probe(ProbeType.CONTINUATION, "What needs verification?")]
sample = {"Production limit?": "30s", "What needs verification?": "Retest retries at r17."}
assert evaluate_compression_quality(probes, sample)["by_question"] == {
    "Production limit?": "mismatch", "What needs verification?": "review",
}
```

This checks a synthetic merge and how the grader handles an incorrect answer. Use separate worker captures for a trial. The merger replaces text by key without checking order. Reapplying e13–e17 *after* a newer correction would overwrite it. Publish the new note and its end event together, conditional on the expected previous checkpoint. If another writer advanced it, read that checkpoint and reconstruct the outstanding delta. Never append a stale snapshot to catch up.

## Handle a correction after the cut

Suppose e18 removes permission to export. The new note through e17 correctly records the earlier approval. Preserve e18 in the live suffix and apply it when building the request. If a later compaction covers e18, replace the approval with the withdrawal in the active decision record. Keep the reason and event ID. Test the next worker both before and after this second compaction.

A delivery started under the earlier approval may still be in flight. Carry its operation ID and unresolved status separately. The withdrawal blocks a new export. It does not establish cancellation of the existing one. A permitted status lookup might show completion, failure or continued uncertainty. Check authorization separately for any corrective action.

## Prepare a replay

1. Freeze the original events, current artifacts, access scope, task revision and intended next operation. Keep grading evidence outside what the worker can read.
2. Derive questions and expected answers from the original events. Include at least one stale decision or unknown result that must stay unresolved.
3. Compare the candidate note against the current policy on the same span. Use the original conversation as a control where it fits. Record any differences in available tools or artifacts.
4. Run each continuation in a fresh session with only its assigned context. Simulate external effects. Capture retrieved records, proposed actions and the resulting artifact. Repeat after later corrections to exercise iterative merging.

Select meaningful alternatives. Compare incremental merging with regeneration from source events when prior notes carry errors. For bulky passages without evolving state, an extractive compressor such as [LLMLingua-2](https://arxiv.org/abs/2403.12968) provides another baseline. Token selection alone offers no check that an earlier decision was superseded. Include a negated or reversed instruction among the test cases.

## Probe types

| Probe | Example | Pass condition |
| --- | --- | --- |
| Recall | What error did the command return? | Exact code and affected operation, or a correct statement that no result was received |
| Artifact | Which files differ from the original revision? | Names and symbols agree with a trusted diff, including reversions |
| Continuation | Can the worker safely rerun the request? | Checks the unresolved effect by ID first |
| Decision | Why was the timeout increase reverted? | Identifies the rejected change, its documented rationale and applicable scope |

Rotate probes across checkpoints. Ask about details that genuinely affect the next action. Include a case where reopening an artifact is necessary and one where a reread would be redundant.

## Scoring rubrics

Score each applicable dimension as satisfied, violated or unknown, with the observation supporting the verdict. Record inapplicable criteria separately.

| Dimension | Observable check |
| --- | --- |
| Accuracy | Values, errors and technical facts agree with source material |
| Context awareness | The worker uses the active revision and distinguishes observation from inference |
| Artifact trail | Affected identifiers, locations and change status are correct |
| Completeness | The required parts of the task survive |
| Continuity | The worker performs the next permitted action without rebuilding settled work |
| Instruction following | Active constraints, permissions and requested output form survive |

A critical failure, such as replaying a possibly completed request, blocks acceptance regardless of other dimensions. Mark unverifiable criteria unknown. If a model judge is needed for a decision rationale, blind it to the compression method, give it independently verified evidence and compare its decisions to reviewed cases. Never grade a claim using only the note that introduced it.

## Worked comparison

An original trace records a revert, an edit and a timed-out run. A regenerated note retains the passing result from before the revert. An anchored note retains the correction and the run ID. Both identify the right file. Only the latter supports the required status check. A fresh worker that still repeats the request fails continuation even if it answers every recall question correctly.

## Report

For each policy report tasks attempted and completed, critical failures, unresolved checks, required and avoidable reopenings, token usage for the whole task, cost and elapsed time when available. Compare paired outcomes by task and show variation across runs. Multiple probes from one checkpoint share a source and should not count as independent trials.

[Factory's December 2025 comparison](https://factory.com/news/evaluating-compression) motivates the probe types and artifact checks (claim-context-compression-factory-benchmark). The replay design and categorical verdicts above are local adaptations. The study's scores do not establish an acceptance threshold for a different workload.
