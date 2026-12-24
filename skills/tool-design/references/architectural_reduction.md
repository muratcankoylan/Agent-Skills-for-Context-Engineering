# Test whether fewer tools improve an agent

Use this when a trace shows the agent hopping between overlapping search, planning and schema tools. For individual argument errors or response design, see [tool examples](best_practices.md).

## What changed in d0

[Vercel's account of d0](https://vercel.com/blog/we-removed-80-percent-of-our-agents-tools) describes an internal service that translates Slack questions into analytics queries. Its original catalog included separate tools for schema search, join discovery, planning, validation and reporting. The redesign let Claude Opus 4.5 inspect a sandboxed copy of a Cube semantic layer. That directory already described dimensions, measures and permitted joins.

The article describes a single exploration tool. Its code sample also exposes SQL execution separately. Keep this distinction when interpreting the result. The team reported better completion and lower average latency, token use and step count on a small internal query set (claim-tool-design-vercel-d0-reduction). A difficult query that previously exhausted its steps succeeded in the redesign. The comparison changed retrieval and orchestration along with the catalog. It cannot isolate the effect of tool count or establish a safe default for other data systems.

## Run a narrower comparison

For a failing question such as “Which regions had the largest increase in active customers?”, inspect how the agent found the metric definition, time window, entity grain and join path. An undocumented definition is a data problem. An agent repeatedly choosing between equivalent lookup tools suggests an interface problem.

| Variant | Change | What the result can tell you |
| --- | --- | --- |
| Baseline | Replay the existing catalog with a fixed data snapshot | Where the first incorrect decision occurs |
| Documentation | Keep the catalog and repair definitions or examples | Whether better source material alone fixes the failure |
| Interface | Give the agent bounded search and read access to the same repaired catalog | Whether the remaining specialist lookups add value |

Keep the model, task set, allowed records, query limits and total budget matched. Preserve server-side query controls, scope checks, audit records and result limits in every variant. A scoped search and read interface can test the discovery hypothesis without granting general command execution.

For the regional comparison, give the fixture one customer with two qualifying orders in a region. Counting joined rows inflates the number of customers. Keep the expected customer IDs as well as the aggregate so a duplicate cannot cancel an omission. If the specialist lookup enforces the correct grain, show how the proposed interface recovers that rule and where it will be checked.

## Decide what to keep

Check expected values and row counts against a trusted fixture, including a join that would double-count customers. Include an ambiguous definition, an inaccessible table and a question with no matching rows. A valid clarification, a denied request and a verified empty result are distinct outcomes.

Compare errors by task, calls, total bytes, elapsed time and maintenance effort. Keep a specialized tool if it enforces an invariant the simpler design lost or resolves a recurring ambiguity more reliably. Retest the boundary when the model, data definitions or permissions change.
