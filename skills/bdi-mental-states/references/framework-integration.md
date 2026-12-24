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

Export the adapter state to the local vocabulary. Run both queries again. Compare the rows by holder, source, proposition, polarity, effective interval and receipt time, inspecting unprojected fields directly in the exported graph. Add a second agent who received the report later. Its cutoff must be independent.

If the target retains only a current value, keep historical assertions in an external event log or mark retrospective questions unsupported. A serializer that drops the distinction between `false` and an absent value cannot reliably reconstruct the closure. Resolve any loss of evidence or scope before relying on the adapter for plan selection.
