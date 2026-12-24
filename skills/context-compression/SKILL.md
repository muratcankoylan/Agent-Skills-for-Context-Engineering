---
name: context-compression
description: "Compress a conversation into a shorter working summary. Preserve decisions, corrections, file changes and open risks across repeated compactions."
---

# Write a checkpoint the next worker can act on

Start with the decision the worker will face when the conversation resumes. Identify what it must know, what it must verify and what would force it to wait. Keep the current goal, scope, acceptance test and user corrections visible. If asked for a handoff, deliver the checkpoint and leave execution to the successor.

## Choose where to cut

Prefer a completed unit of work, such as the transition from diagnosis to testing a patch. If the next tool result could exhaust the window, arrange a bounded read or checkpoint first. Check that the summarization request itself fits. Budget the resumed request separately, including trusted instructions, current tool definitions, summary, recent exchanges, expected result and reply.

Mark the last covered event. Retain complete later exchanges, including corrections received while the summary was being written. Keep each tool call with its results. If a call is pending, leave the exchange live or carry the unresolved operation explicitly into a fresh session. Never fabricate a result to close a pair.

If a single large listing dominates the history, a verified reference may suffice. For a large migration, [change the working set at each phase](references/evaluation-framework.md#hand-off-a-migration-in-stages). Keep the evidence and revision that justify the plan.

## Carry forward the decisions that still hold

Read the previous note and the span leaving the window. Reconcile changes against the source events, preserving unrelated records. Rebuild disputed parts from their sources. Use exact identifiers for paths, error codes, revisions, operations and signatures. Let the runtime supply current instructions and tool schemas. Keep generated interpretations separate from those instructions.

| Record | Match by | Retain |
| --- | --- | --- |
| Decision | Question and scope | Current choice, constraint, reason an alternative failed |
| Artifact | Path or symbol and revision | Read, proposed, created, edited or reverted status and exact change |
| Check | Run ID and tested revision | Result, coverage and any later edit that invalidated it |
| External action | Account, operation ID and exact request | Attempt, receipt, unresolved effect and permitted status check |

A staging exception leaves the production rule intact. A revert changes the artifact and can invalidate earlier checks. Verify that every essential reference is readable by the successor for the required lifetime. Where permitted, retain the critical excerpt if a source will expire. Exclude credentials.

On later passes, [apply only events beyond the last cut](references/evaluation-framework.md#check-a-second-merge). Resolve gaps or forks at the last common checkpoint. The [offline helper](scripts/compression_evaluator.py) merges reviewed updates shaped as `{section: {record_id: text}}` in caller order. Omission preserves a record, so record reversals explicitly.

## Example of an interrupted retry test

The developer reverted a timeout increase after a test passed, changed the retry logic and ran the test again. A note saying “tests green” would invite a duplicate submission.

```text
Goal      Prevent duplicate requests. Keep the public timeout unchanged.
Change    src/client.py, retry_policy at r17 now checks request identity.
Reverted  r16 timeout increase masked the duplicate.
Evidence  Only r16 passed. Run T9 at r17 timed out after dispatch.
Unknown   How many submissions the fixture service accepted for T9.
Next      Read the service's T9 ledger before considering another attempt.
Done when The r17 test confirms one submission and the original timeout.
```

A matching receipt can resolve the submission count if the ledger is complete. The timeout check remains open.

## Verify continuity

Give a fresh worker the proposed note and only the references available after resumption. Check which revision it trusts, what it would repeat and what remains unknown. Repeat after a correction. The [probe protocol](references/evaluation-framework.md) covers recall, artifacts, decisions and continuation. `evaluate_compression_quality(probes, captures)` checks literal answers by question and flags open responses for review.

For a policy comparison, fork a trace before dispatch and again just after it. Continue from the full history and the compressed one under the same executor and remaining budget. Simulate external effects. A successor that repeats T9 without checking its outcome fails the exercise. Include the cost of compression, rereads and rework. Match retained size when comparing two summarizers. [CompAct-Bench](https://arxiv.org/abs/2611.25673) varies the cut on successful trajectories while controlling the retention ratio. Test failed runs separately to measure recovery.
