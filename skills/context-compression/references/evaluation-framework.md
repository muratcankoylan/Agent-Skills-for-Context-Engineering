# Evaluate continuity after compaction

Start with a checkpoint before compression and an independently verified continuation. Make sure a fresh reader can actually perform the next operation in an isolated copy. A recall quiz alone can miss a consequential omission.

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
