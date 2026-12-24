---
name: bdi-mental-states
description: "Model an agent's beliefs, desires and intentions from RDF observations. Explain its commitments, revise plans when evidence expires and test the explanation with SPARQL."
---

# Explain why an agent committed to a plan

Fix the holder, the decision time and the evidence cutoff. Ask a question that distinguishes the agent's commitment from an observer's later explanation. For example, “Given what the commuter knew at 08:31, why did they choose Highway 280? Which later observation changed the plan?”

## Reconstruct the decision

Keep the observed world state distinct from the agent's interpretation. In the [commuter graph](references/rdf-examples.md), the traffic report describes congestion on Route 101. The agent estimates a delay. Nothing in that observation alone establishes that Highway 280 is open.

Separate belief (what the holder accepts), desire (what the holder wants) and intention (the particular commitment). Build the smallest [set of relations](references/bdi-ontology-core.md) that explains the choice. Give observations stable source IDs and revisions. For each adopted belief, record its holder, proposition, polarity, supporting evidence, validity interval and when the agent learned it. A second agent may draw a different conclusion from the same report.

| Record | Example |
| --- | --- |
| B1 | The commuter expects a delay on Route 101 based on report R1. |
| D1 | Arrive by 09:00. This goal predates R1. |
| B2 | The commuter believes Highway 280 is open based on report R2. |
| I1 | Pursue D1 via Highway 280 while B1 and B2 hold and R2's arrival estimate meets the deadline. |
| P1 | Exit Route 101 and merge onto Highway 280. |

R2 estimates arrival at 08:55. Remove R2 and the delay on Route 101 still holds, but there is no evidence that the alternative would work. Under [open-world semantics](https://www.w3.org/TR/owl2-primer/), a missing closure statement leaves the route's status unknown.

The route and the arrival estimate can change independently. If a correction keeps Highway 280 open but moves arrival to 09:05, B2 can still be true while P1 misses D1. Recompute the deadline check on the estimate available at the decision time. Record the failed condition alongside the belief IDs. Split [independently revisable facts](references/bdi-ontology-core.md) before reusing this example with a live feed.

To explain why the agent rejected another plan, locate the alternatives and selection rule recorded at deliberation. If the graph only shows I1, report its recorded support and leave the comparison unknown. A plausible alternative supplied afterward cannot establish what the commuter considered.

## Reconstruct the effect of a late correction

Report R3 reaches the commuter at 08:34 with a closure effective at 08:32. Record B3 as an explicit rejection of the proposition that Highway 280 is open. Supersede B2 for the affected interval. At receipt, suspend I1 and retain D1 for replanning. Preserve the earlier adoption decision and the reason for suspension. Keep authorization, attempted execution and observed arrival separate.

Run the [SPARQL checks](references/sparql-competency.md) against the fixture before adapting them to your trace.

- At 08:33, using only evidence received by then, the agent still relies on R2.
- At 08:34, the agent knows the closure applied at 08:33.
- A query for another commuter returns no commitment from this trace.

Bind the agent and intention explicitly. Query the beliefs supporting I1 independently of those motivating D1. The adoption query returns both supporting beliefs even though D1 has no recorded motivating belief. Requiring the same belief in both roles would lose the decision.

Before reconstructing the actions, walk P1 from its unique start. Report any cycle, missing start or unexpected branch. Reachability alone cannot establish execution order.

Return the holder, effective time, evidence cutoff, sources and surviving options. An answer for the original fixture could read

> At 08:31 the commuter adopted P1 using reports R1 and R2. At 08:34 they learned that Highway 280 had closed at 08:32. S1 records suspension of intention I1. The 09:00 goal remains. The graph contains no evidence of arrival.

A later result needs its own [execution record](references/framework-integration.md).

For a [rule engine adapter](references/framework-integration.md), verify the deployed vocabulary, prefix declarations and time representation. Round-trip the example through the adapter and rerun the three checks. Report any loss of ownership, polarity, evidence or timing before enabling plan execution.
