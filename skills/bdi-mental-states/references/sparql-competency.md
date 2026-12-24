# Query the decision and its revision

Load the [Turtle fixture](rdf-examples.md) into an empty default graph. Each query declares its own prefixes and uses [SPARQL 1.1](https://www.w3.org/TR/sparql11-query/). No reasoning plugin is required.

## What justified adopting I1?

Bind both the agent and the commitment. A belief that motivates a desire can differ from the beliefs that make a plan viable. Use separate variables and keep the motivation optional.

```sparql
PREFIX ex: <https://example.org/commute/>
SELECT ?desire ?plan ?support ?report ?motivation WHERE {
  VALUES (?agent ?intention) { (ex:Commuter ex:I1) }
  ?intention a ex:Intention ; ex:holder ?agent ; ex:adopted ?at ;
             ex:pursues ?desire ; ex:plan ?plan ; ex:support ?support .
  ?desire a ex:Desire ; ex:holder ?agent ; ex:adopted ?goalTime .
  ?support a ex:Belief ; ex:holder ?agent ; ex:evidence ?report ;
           ex:proposition ?claim ; ex:positive ?polarity ;
           ex:learned ?learned ; ex:from ?start ; ex:until ?end .
  ?report a ex:Report ; ex:source ?source ; ex:revision ?revision .
  FILTER(?goalTime <= ?at && ?learned <= ?at && ?start <= ?at && ?at < ?end)
  OPTIONAL {
    ?desire ex:motivatedBy ?motivation .
    ?motivation a ex:Belief ; ex:holder ?agent ; ex:learned ?when .
    FILTER(?when <= ?goalTime)
  }
}
ORDER BY ?support
```

Compare the set of required belief IDs with the returned IDs. Counting rows alone can hide missing support when multiple motivations join the same belief. Expect two rows, `(D1, P1, B1, R1)` and `(D1, P1, B2, R2)`, both with `?motivation` unbound. Replace `ex:Commuter` with `ex:Other` to expect zero rows. Remove R2's report triples and the B2 row disappears. Require both supports before accepting the explanation. This query reconstructs recorded adoption. It cannot establish that I1 remains active or that adopting it was sound.

## Did the alternative satisfy the recorded deadline?

The following query checks one precondition at adoption using the estimate and the route from the same report. In a store with multiple revisions, first resolve conflicting and superseded reports for that holder at the adoption time. Validate that each field has one value. Otherwise a matching row can hide another, contradictory estimate.

```sparql
PREFIX ex: <https://example.org/commute/>
SELECT ?report ?eta ?deadline (?eta <= ?deadline AS ?onTime) WHERE {
  ex:I1 ex:holder ex:Commuter ; ex:adopted ?at ;
        ex:pursues ?desire ; ex:support ?belief .
  ?desire ex:holder ex:Commuter ; ex:arriveBy ?deadline .
  ?belief ex:holder ex:Commuter ; ex:proposition ex:Open280 ;
          ex:positive true ; ex:evidence ?report ;
          ex:learned ?seen ; ex:from ?start ; ex:until ?end .
  ?report a ex:Report ; ex:route ex:Highway280 ; ex:condition ex:Open ;
          ex:estimatedArrival ?eta .
  FILTER(?seen <= ?at && ?start <= ?at && ?at < ?end)
}
```

R2 gives `true` at 08:55 and at exactly 09:00. Change only the estimate to 09:05 and expect `false`. Remove the estimate and expect no row. A missing or unbound answer leaves feasibility unknown. In all three variants the graph can still record the original adoption.

## What was known about 08:33?

Hold the effective time fixed. Vary the evidence cutoff to either side of B3's arrival. In this fixture a correction supersedes one prior belief for the overlapping interval.

```sparql
PREFIX ex: <https://example.org/commute/>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
SELECT ?cutoff ?belief ?open ?report WHERE {
  VALUES ?agent { ex:Commuter }
  VALUES ?time { "2026-01-04T08:33:00Z"^^xsd:dateTime }
  VALUES ?cutoff {
    "2026-01-04T08:33:00Z"^^xsd:dateTime
    "2026-01-04T08:34:00Z"^^xsd:dateTime
  }
  ?belief a ex:Belief ; ex:holder ?agent ; ex:proposition ex:Open280 ;
          ex:positive ?open ; ex:evidence ?report ;
          ex:from ?start ; ex:until ?end ; ex:learned ?seen .
  ?report a ex:Report .
  FILTER(?seen <= ?cutoff && ?start <= ?time && ?time < ?end)
  FILTER NOT EXISTS {
    ?revision a ex:Belief ; ex:holder ?agent ; ex:proposition ex:Open280 ;
              ex:supersedes ?belief ; ex:from ?s ; ex:until ?e ; ex:learned ?new .
    FILTER(?new <= ?cutoff && ?s <= ?time && ?time < ?e)
  }
}
ORDER BY ?cutoff
```

Expect `(08:33, B2, true, R2)` followed by `(08:34, B3, false, R3)`. Set `?time` to 08:31 and both cutoffs yield B2. At 09:00 neither interval covers the requested time. An empty result means unknown. Conflicting rows require review.

## Can the plan be traversed?

Retrieve edges with `ex:P1 ex:first ?start . ?start ex:next* ?task . OPTIONAL { ?task ex:next ?successor }`. A property path gives reachability. Walk from the unique start to recover order. During import, reject missing starts, repeated nodes and multiple successors for this linear plan. If the task inventory is independently supplied, compare it to the visited set as well. A disconnected task is invisible to this traversal.

To ask which actions actually occurred, add the separate [attempt and receipt fixture](framework-integration.md). Query `?attempt ex:intention ex:I1 ; ex:holder ex:Commuter ; ex:task ?task . OPTIONAL { ?effect ex:attempt ?attempt ; ex:condition ?result }`. Inspect unmatched attempts. Only the exit has an observation in that fixture.

## Replay in memory

From the references directory, run the following with Python and RDFLib available. It reads only the two local Markdown files. Run the assertions on the original fixture before trying the mutations above.

```python
from pathlib import Path
from rdflib import Graph, Namespace

def blocks(name, language):
    text = Path(name + ".md").read_text(encoding="utf-8")
    marker = chr(96) * 3
    return [part.split(marker, 1)[0]
            for part in text.split(marker + language + "\n")[1:]]

example, = blocks("rdf-examples", "turtle")
adoption, deadline, status = blocks("sparql-competency", "sparql")
g = Graph().parse(data=example, format="turtle")
ex = Namespace("https://example.org/commute/")
rows = [tuple(r) for r in g.query(adoption)]
assert rows == [(ex.D1, ex.P1, ex.B1, ex.R1, None),
                (ex.D1, ex.P1, ex.B2, ex.R2, None)]
assert not list(g.query(adoption.replace("ex:Commuter", "ex:Other")))
for time, expected in [("08:55", True), ("09:00", True), ("09:05", False)]:
    changed = Graph().parse(data=example.replace("08:55", time), format="turtle")
    assert [(r.report, r.onTime.toPython()) for r in changed.query(deadline)] == [
        (ex.R2, expected)]
without_report = Graph().parse(data=example, format="turtle")
without_report.remove((ex.R2, None, None))
assert {r.support for r in without_report.query(adoption)} == {ex.B1}
assert not list(without_report.query(deadline))
changed.remove((ex.R2, ex.estimatedArrival, None))
assert not list(changed.query(deadline))
assert {r.support for r in changed.query(adoption)} == {ex.B1, ex.B2}
assert [(r.cutoff.toPython().minute, r.belief, r.open.toPython(), r.report)
        for r in g.query(status)] == [(33, ex.B2, True, ex.R2),
                                      (34, ex.B3, False, ex.R3)]

earlier = status.replace('?time { "2026-01-04T08:33', '?time { "2026-01-04T08:31')
expired = status.replace('?time { "2026-01-04T08:33', '?time { "2026-01-04T09:00')
assert [r.belief for r in g.query(earlier)] == [ex.B2, ex.B2]
assert not list(g.query(expired))

def steps(graph):
    start, = graph.objects(ex.P1, ex.first)
    seen = []
    while start is not None:
        if start in seen:
            raise ValueError("cycle in plan")
        seen.append(start)
        successors = list(graph.objects(start, ex.next))
        if len(successors) > 1:
            raise ValueError("ambiguous successor")
        start = successors[0] if successors else None
    return seen

assert steps(g) == [ex.Exit101, ex.Merge280]
for edge in [(ex.Merge280, ex.next, ex.Exit101), (ex.Exit101, ex.next, ex.Other)]:
    g.add(edge)
    try:
        steps(g)
    except ValueError:
        pass
    else:
        raise AssertionError("accepted an invalid chain")
    g.remove(edge)
```
