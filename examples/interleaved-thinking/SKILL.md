---
name: reasoning-trace-optimizer
description: "Diagnoses repeated agent failures using recorded actions and tool results. Use to isolate the first unsupported decision and test a prompt or harness change against the same case."
---

# Reproduce a failure from a trace

Start with a failed outcome and its verifier. Find the first point where the agent acted without the evidence it needed. Match each relevant tool call to its result by ID. Distinguish a failed request, an empty response and a result the agent ignored. Use authorized records and redact secrets. If only the final answer survives, describe the missing observation and design a replay.

## Decide what to change

A search returned a report title, the fetch timed out and the answer cited a number from that report. Replay the task with a successful fetch, a timeout and a document that omits the number.

| Observation | Change to test |
| --- | --- |
| The fetch result lacks a status field | Make the tool distinguish missing content from successful retrieval. |
| A timeout is visible but the answer cites the number | Require a retrieved passage or an explicit gap. |
| A retrieved passage describes a different release | Preserve the source revision and check it against the request. |

Keep the starting state, task, budget and tools fixed except for the proposed change. Grade citation support as well as whether the agent still answers when the evidence is present. Save the failing fixture and the smallest change that corrects it. Report unresolved cases separately.

## Turn a finding into a draft

The [example package](README.md) can collect new traces and propose changes using a configured model endpoint. Use existing sanitized captures first. A live run sends data to the configured service and may incur charges. Check authorization, budget and tool side effects before starting it.

Treat analyzer scores as prompts for investigation. A parsing fallback can produce a numeric score without a valid judgment. Review the original observation before accepting any recommendation.

Generate drafts outside automatic discovery. Inspect the instructions and provenance for sensitive data or inherited commands, then test the procedure on an unseen case. Keep the original prompt available for rollback.
