# Test a BDI adapter before connecting it to actions

Run the [commuter fixture](rdf-examples.md) through the adapter with execution disabled. Preserve a copy of the input graph and the [query results](sparql-competency.md). For each mapped field, record the exact source predicate, target field, type and behavior on missing values. Resolve full IRIs before comparing names.

## Simulate receipt in order

| Replay step | State the adapter must expose |
| --- | --- |
| Load D1, R1 and B1. | A deadline and expected delay. The alternative route is still unverified. |
| Load R2 and B2, then I1 and P1. | The choice at 08:31 has both supports. The arrival estimate satisfies the deadline. No travel has been observed. |
| Advance to 08:33 without delivering R3. | The agent's available route evidence is R2. |
| Deliver R3 and B3 at 08:34. | A policy requiring an open route must now block P1 and reconsider I1. The deadline still applies. |
| Read recorded suspension S1. | The audit log has a suspension attributed to B3. No execution or arrival follows from that record. |

When testing a controller's ability to **produce** a suspension, withhold S1 as the expected output and compare its emitted event with S1. Replaying S1 as input only tests ingestion. Re-deliver the same source revision and check that it causes no duplicate transition. Reject the same revision with changed content.

## Round-trip and compare

Export the adapter state to the local vocabulary. Rerun the adoption, deadline and route status queries. Compare the rows by holder, source, proposition, polarity, effective interval and receipt time, inspecting unprojected fields directly in the exported graph. Add a second agent who received the report later. Its cutoff must be independent.

If the target retains only a current value, keep historical assertions in an external event log or mark retrospective questions unsupported. A serializer that drops the distinction between `false` and an absent value cannot reliably reconstruct the closure. Resolve any loss of evidence or scope before relying on the adapter for plan selection.

## Map observations into an agent and actions back into RDF

Keep one operation ID across retries of the same logical action. Give each attempt its own ID. A rule engine might map the commuter's input and output as follows.

| Boundary | Check and emit |
| --- | --- |
| Report to belief store | Resolve the authenticated source, revision, route and validity. Store receipt time for this holder. Accept an open or closed status only through the corresponding explicit rule. |
| Belief store to planner | Query eligible assertions at the planning cutoff. Evaluate route status and the estimated arrival against the deadline. Keep rejected alternatives and the inputs to the chosen rule. |
| Planner to executor | Verify the selected task is next in the plan. Recheck prerequisites, permission and suspension immediately before dispatch. Record the attempt under the specific intention. |
| Executor to graph | Match a trusted observation to the holder, attempt, task and destination. Store the observed effect with its source and effective time. Match the effect to the goal independently. |

For example, suppose the agent attempted the exit at 08:31:30 before R3 arrived. A receipt for the exit says nothing about the merge or arrival. Add these triples **only in a separate replay with that receipt**.

```turtle
@prefix ex: <https://example.org/commute/> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
ex:A1 a ex:Attempt ; ex:operation ex:Leave101 ; ex:holder ex:Commuter ; ex:intention ex:I1 ;
    ex:task ex:Exit101 ; ex:at "2026-01-04T08:31:30Z"^^xsd:dateTime .
ex:E1 a ex:Observation ; ex:attempt ex:A1 ; ex:source ex:ExitSensor ;
    ex:condition ex:Exited101 ; ex:at "2026-01-04T08:31:45Z"^^xsd:dateTime .
```

If the receipt arrives after suspension, reconcile the earlier effect and leave the merge blocked. Withhold the receipt in another trial. The attempt remains unresolved. If another agent receives E1, it may adopt a belief about the exit under its own rules and receipt time. It does not inherit the commuter's intention.

For a language-model adapter, request a proposed mapping from source IDs to a bounded set of propositions and rule IDs. Resolve every ID against the input graph and rerun the rule in code. Keep suggestions separate from accepted assertions. Try a plausible route with no supporting report, a report addressed to the other holder and a valid assertion with a malformed time. None should authorize dispatch.
