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

## Represent a decision that can be revised

Keep the observation, the event that led to adoption and the state that persisted afterward distinct. In the fixture, B2 asserts that the route is open. The estimated arrival is a field on R2. The controller must check that field separately. For a domain with independent updates, represent the two facts as separate assertions.

| Assertion held by the commuter | Evidence | Condition for selecting P1 |
| --- | --- | --- |
| Highway 280 is open | Route status in R2 | Positive and valid for the intended trip |
| Arrival via Highway 280 is estimated at 08:55 | Estimate in R2 | Valid for this departure and no later than D1's deadline |

Record the required assertions, the comparison rule and its inputs at adoption. A changed estimate replaces the estimate only. A closure makes the plan unusable even if the estimate still looks favorable. A corrected report from a different source may create a conflict. Resolve authority before creating a replacement link. A later timestamp by itself does not give one feed priority.

For a compound goal, state which clauses must all hold and which offer alternatives. If either a train or an open road suffices, losing road access invalidates the road plan. Keep the deadline, then check whether a train actually meets it. Record a fresh commitment if the agent chooses that option. An absent route assertion leaves that option unverified.

Preserve a deliberation event when the question is *why this choice over another*. Link the holder, time, alternatives considered, evidence revisions, rejection reasons and selected intention. If the system logged only the outcome, label any reconstructed comparison as a hypothesis. Generating a plausible reason after the fact cannot supply the missing event.

## Distinguish a corrected source from a revised belief

If R3 exists but B3 is absent, the feed may already have reported the closure and the commuter may still be unaware of it. If B3 exists without S1, the commuter has adopted the correction but the controller's response is unverified. Query those three records separately when explaining a missed transition. Preserve the source revision, receipt event and planner decision so a reviewer can distinguish delivery latency from a failed rule.

## Before acting

A `Plan` begins with `first` and follows `next` links. Validate that this simple chain is finite and unambiguous. More complex workflows need an explicit branching policy. Store attempts, permissions and observed results separately. Under the [open-world assumption](https://www.w3.org/TR/owl2-primer/), a missing triple can mean that the graph is incomplete. Validate required records against the application's input contract before treating a missing result as actionable.
