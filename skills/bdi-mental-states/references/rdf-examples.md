# A commuter decides before the closure report arrives

Save this block as `commute.ttl` or parse it directly as Turtle. It is a synthetic decision trace with a [local vocabulary](bdi-ontology-core.md). All times are UTC. The graph contains no inferred triples or external imports.

```turtle
@prefix ex: <https://example.org/commute/> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

ex:Commuter a ex:Agent .
ex:Other a ex:Agent .

ex:D1 a ex:Desire ; ex:holder ex:Commuter ;
    ex:adopted "2026-01-04T08:00:00Z"^^xsd:dateTime ;
    ex:arriveBy "2026-01-04T09:00:00Z"^^xsd:dateTime .

ex:R1 a ex:Report ; ex:source ex:TrafficFeed ; ex:revision 7 ;
    ex:route ex:Route101 ; ex:condition ex:Congested .
ex:R2 a ex:Report ; ex:source ex:RouteFeed ; ex:revision 40 ;
    ex:route ex:Highway280 ; ex:condition ex:Open ;
    ex:estimatedArrival "2026-01-04T08:55:00Z"^^xsd:dateTime .
ex:R3 a ex:Report ; ex:source ex:RouteFeed ; ex:revision 41 ;
    ex:route ex:Highway280 ; ex:condition ex:Closed .

ex:B1 a ex:Belief ; ex:holder ex:Commuter ; ex:evidence ex:R1 ;
    ex:proposition ex:DelayOn101 ; ex:positive true ;
    ex:learned "2026-01-04T08:30:00Z"^^xsd:dateTime ;
    ex:from "2026-01-04T08:30:00Z"^^xsd:dateTime ;
    ex:until "2026-01-04T09:00:00Z"^^xsd:dateTime .
ex:B2 a ex:Belief ; ex:holder ex:Commuter ; ex:evidence ex:R2 ;
    ex:proposition ex:Open280 ; ex:positive true ;
    ex:learned "2026-01-04T08:30:30Z"^^xsd:dateTime ;
    ex:from "2026-01-04T08:30:00Z"^^xsd:dateTime ;
    ex:until "2026-01-04T09:00:00Z"^^xsd:dateTime .
ex:B3 a ex:Belief ; ex:holder ex:Commuter ; ex:evidence ex:R3 ;
    ex:proposition ex:Open280 ; ex:positive false ; ex:supersedes ex:B2 ;
    ex:learned "2026-01-04T08:34:00Z"^^xsd:dateTime ;
    ex:from "2026-01-04T08:32:00Z"^^xsd:dateTime ;
    ex:until "2026-01-04T09:00:00Z"^^xsd:dateTime .

ex:I1 a ex:Intention ; ex:holder ex:Commuter ;
    ex:adopted "2026-01-04T08:31:00Z"^^xsd:dateTime ;
    ex:pursues ex:D1 ; ex:support ex:B1, ex:B2 ; ex:plan ex:P1 .
ex:P1 a ex:Plan ; ex:first ex:Exit101 .
ex:Exit101 ex:next ex:Merge280 .

ex:S1 a ex:Suspension ; ex:intention ex:I1 ; ex:reason ex:B3 ;
    ex:at "2026-01-04T08:34:00Z"^^xsd:dateTime .
```

To test a controller, supply observations in receipt order and withhold S1 until after it reports its decision. To audit an existing trace, include S1 and verify its recorded cause. These runs answer different questions.

Run the [decision and time queries](sparql-competency.md). R1 observes congestion. The predicted delay belongs to the commuter. R2's arrival estimate meets the deadline, but the graph contains no arrival observation. B3 revises the route status without erasing what the agent knew when adopting I1.
