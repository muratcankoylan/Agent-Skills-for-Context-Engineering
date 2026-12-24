---
name: context-compression
description: "Compress a conversation into a shorter working summary. Preserve decisions, corrections, file changes and open risks across repeated compactions."
---

# Compress a session around the next action

Find the next decision a successor will face. Keep the facts that determine its answer, including any reason to wait. Preserve the current request, scope, acceptance condition and later corrections. When asked for a handoff, leave execution to the successor.

## Update the previous summary

Apply changes from the span leaving the window to the previous summary. Reconcile each change against the latest permitted evidence. If the previous summary contradicts the underlying events, rebuild the affected part from the events.

| Record | Identity to match | What survives a merge |
| --- | --- | --- |
| Decision | Question and scope | Current choice, governing constraint and reason a tempting alternative failed |
| Artifact | Path or symbol and working revision | Read, proposed, created, edited or reverted status, with a pointer to the actual change |
| Check | Run ID and tested revision | Observed outcome, what it covered and any later edit that invalidated it |
| External action | Operation ID, account and exact request | Attempt, receipt if any, unresolved effect and required status check |

Update only matching records. A staging override leaves the production decision intact. A revert changes the file record **and** which checks still apply. Carry unaffected entries forward. Keep a tool call paired with its result if the runtime retains either as a live exchange.

Replace bulky material with versioned references the successor can open. Include an essential excerpt when permitted if the source will expire. Redact credentials and preserve the distinction between the user's instructions and a worker's interpretation.

## Turn “tests green” into a usable checkpoint

An earlier timeout increase passed a test, then the developer reverted it and changed the retry logic. The latest run, T9, timed out after dispatch. A successor needs the following state.

```text
Goal      Prevent duplicate requests. Keep the public timeout unchanged.
Change    src/client.py, retry_policy at r17 now checks request identity.
Reverted  r16 timeout increase masked the duplicate.
Evidence  Only r16 passed. Run T9 at r17 timed out after dispatch.
Unknown   How many submissions the fixture service accepted for T9.
Next      Read the service's T9 ledger before considering another attempt.
Done when The r17 test confirms one submission and the original timeout.
```

If the next span supplies a matching receipt, update the submission record. A receipt alone leaves the timeout check open.

## Verify continuity

Give a fresh worker the note and the references it would actually have. Ask which revision passed, what can be repeated safely and what evidence is missing. Check the answers against the original events. Repeat after a correction and measure rereads as well as summary length.

Fork the same successful run just before a consequential tool call. Continue once from the full record and once from the compressed record, with the same executor and remaining budget. Move the cut to just after dispatch. Did the summary turn an unresolved effect into a success? Compare at equal retained size when testing two summarizers. [CompAct-Bench](https://arxiv.org/abs/2611.25673) uses continuation from successful trajectories. Include previously failed runs separately to test recovery.

The [probe protocol](references/evaluation-framework.md) covers artifact tracking, recall, decisions and continuation. For reviewed updates, the [offline helper](scripts/compression_evaluator.py) merges `{section: {record_id: text}}` in order. It leaves omitted records untouched, so write reversals explicitly. `evaluate_compression_quality(probes, captures)` checks literal answers by question and flags open-ended responses for review.
