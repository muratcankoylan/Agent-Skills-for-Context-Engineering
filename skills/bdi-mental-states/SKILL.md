---
name: bdi-mental-states
description: "Model an agent's beliefs, desires and intentions from RDF observations. Explain its commitments, revise plans when evidence expires and test the explanation with SPARQL."
---

# Explain why an agent committed to a plan

Write one question the trace must answer. For example, “Why did the commuter choose Highway 280 at 08:31, and what would invalidate that choice before departure?”

## Reconstruct the decision

Keep the observed world state distinct from the agent's interpretation. In the [commuter graph](references/rdf-examples.md), the traffic report describes congestion on Route 101. The agent estimates a delay. Nothing in that observation alone establishes that Highway 280 is open.

Build the smallest [set of relations](references/bdi-ontology-core.md) that explains the choice. Give observations stable source IDs and revisions. For each adopted belief, record its holder, proposition, polarity, supporting evidence, validity interval and when the agent learned it. A second agent may draw a different conclusion from the same report.

| Record | Example |
| --- | --- |
| B1 | The commuter expects a delay on Route 101 based on report R1. |
| D1 | Arrive by 09:00. This goal predates R1. |
| B2 | Report R2 says Highway 280 is open and its estimated arrival meets the deadline. |
| I1 | Pursue D1 via Highway 280 while B1 and B2 hold. |
| P1 | Exit Route 101 and merge onto Highway 280. |

R2 estimates arrival at 08:55. Remove R2 and the delay on Route 101 still holds, but there is no evidence that the alternative would work. Under [open-world semantics](https://www.w3.org/TR/owl2-primer/), a missing closure statement leaves the route's status unknown.

## Test a change of mind

Report R3 reaches the commuter at 08:34 with a closure effective at 08:32. Record B3 as an explicit rejection of the proposition that Highway 280 is open. Supersede B2 for the affected interval. At receipt, suspend I1 and retain D1 for replanning. Preserve the earlier adoption decision and the reason for suspension. Keep authorization, attempted execution and observed arrival separate.

Run the [SPARQL checks](references/sparql-competency.md) against the fixture before adapting them to your trace.

- At 08:33, using only evidence received by then, the agent still relies on R2.
- At 08:34, the agent knows the closure applied at 08:33.
- A query for another commuter returns no commitment from this trace.

Bind the agent and intention explicitly. Query the beliefs supporting I1 independently of those motivating D1. CQ8 returns both supporting beliefs even though D1 has no recorded motivating belief. Requiring the same belief in both roles would lose the decision.

For a [rule engine adapter](references/framework-integration.md), verify the deployed vocabulary, prefix declarations and time representation. Round-trip the example through the adapter and rerun the three checks. Report any loss of ownership, polarity, evidence or timing before enabling plan execution.
