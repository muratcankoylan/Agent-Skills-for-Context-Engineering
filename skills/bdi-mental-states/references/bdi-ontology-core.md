# Relations needed to explain a commitment

The [commuter fixture](rdf-examples.md) uses the application namespace `https://example.org/commute/`. The terms below are local modeling choices. No external BDI classes, inverse properties, cardinality axioms or inference rules are assumed. Check the actual ontology version before mapping these predicates to another vocabulary.

| Question | Local representation | Constraint to check on import |
| --- | --- | --- |
| What was observed? | A `Report` with source, revision, route and condition. | Preserve the source ID and revision even when two sources agree. |
| Who accepted which proposition? | A `Belief` with `holder`, `proposition`, boolean `positive` and `evidence` pointing to the report. | Keep each holder's acceptance separate. A negative belief requires explicit evidence. |
| What did the agent want? | A `Desire` with a holder, adoption time and deadline. | A prior desire can lack a recorded `motivatedBy` link. |
| Why this plan? | An `Intention` links its holder to the desire it `pursues`, the `support` beliefs and a `plan`. | Every required support must belong to that holder and be available when adopted. Pursuing a desire does not establish fulfillment. |
| What changed? | A new belief `supersedes` an older one. A `Suspension` records the affected intention, reason and event time. | Preserve the original intention for audit. A corrected observation alone cannot prove that the controller suspended a plan. |

## Two clocks

`from` and `until` delimit the effective interval, including its start and excluding its end. `learned` is the earliest time the holder could use the observation. A correction arriving late can change today's explanation of yesterday's conditions without changing yesterday's decision record. Retain both versions. The [as-of query](sparql-competency.md) assumes validated, explicit replacement links for the same holder and proposition.

## Before acting

A `Plan` begins with `first` and follows `next` links. Validate that this simple chain is finite and unambiguous. More complex workflows need an explicit branching policy. Store attempts, permissions and observed results separately. Under the [open-world assumption](https://www.w3.org/TR/owl2-primer/), a missing triple can mean that the graph is incomplete. Validate required records against the application's input contract before treating a missing result as actionable.
