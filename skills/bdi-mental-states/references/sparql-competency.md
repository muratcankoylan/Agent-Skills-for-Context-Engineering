# Query the decision and its revision

Load the [Turtle fixture](rdf-examples.md) into an empty default graph. Each query declares its own prefixes and uses [SPARQL 1.1](https://www.w3.org/TR/sparql11-query/). No reasoning plugin is required.

## CQ8. What justified adopting I1?

Bind both the agent and the commitment. A belief that motivates a desire can differ from the beliefs that make a plan viable. Use separate variables and keep the motivation optional.

```sparql
PREFIX ex: <https://example.org/commute/>
SELECT ?desire ?plan ?support ?report ?motivation WHERE {
  VALUES (?agent ?intention) { (ex:Commuter ex:I1) }
  ?intention a ex:Intention ; ex:holder ?agent ; ex:adopted ?at ;
             ex:pursues ?desire ; ex:plan ?plan ; ex:support ?support .
  ?desire a ex:Desire ; ex:holder ?agent ; ex:adopted ?goalTime .
  ?support a ex:Belief ; ex:holder ?agent ; ex:evidence ?report ;
           ex:learned ?learned ; ex:from ?start ; ex:until ?end .
  ?report a ex:Report .
  FILTER(?goalTime <= ?at && ?learned <= ?at && ?start <= ?at && ?at < ?end)
  OPTIONAL {
    ?desire ex:motivatedBy ?motivation .
    ?motivation a ex:Belief ; ex:holder ?agent ; ex:learned ?when .
    FILTER(?when <= ?goalTime)
  }
}
ORDER BY ?support
```

Expect two rows, `(D1, P1, B1, R1)` and `(D1, P1, B2, R2)`, both with `?motivation` unbound. Replace `ex:Commuter` with `ex:Other` to expect zero rows. Remove R2's report triples and the B2 row disappears. Require both supports before accepting the explanation. CQ8 reconstructs recorded adoption. It cannot establish that I1 remains active.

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
adoption, status = blocks("sparql-competency", "sparql")
g = Graph().parse(data=example, format="turtle")
ex = Namespace("https://example.org/commute/")
rows = [tuple(r) for r in g.query(adoption)]
assert rows == [(ex.D1, ex.P1, ex.B1, ex.R1, None),
                (ex.D1, ex.P1, ex.B2, ex.R2, None)]
assert not list(g.query(adoption.replace("ex:Commuter", "ex:Other")))
assert [(r.cutoff.toPython().minute, r.belief, r.open.toPython(), r.report)
        for r in g.query(status)] == [(33, ex.B2, True, ex.R2),
                                      (34, ex.B3, False, ex.R3)]
```
