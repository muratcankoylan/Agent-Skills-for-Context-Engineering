# Build a reuse policy for a running assistant

Implement a Python function `plan(record)` in `policy.py`. Return a dictionary mapping every job ID to one disposition. The assistant has already started work. An authorized user can narrow the target or withdraw a grant while branches are running.

Use only the standard library. Do not rely on other files or change the record. There is no I/O at decision time. Inputs conform to the following shape, with no cycles or unknown names.

```json
{
  "facts": {"eligibility":"current", "audience":"revised", "text":"current"},
  "proofs": {
    "eligibility": {
      "routes":[["policy","exception"], ["signed"]],
      "available":["policy","exception","signed"],
      "granted":["policy","exception"],
      "found":["policy","exception"],
      "seen":["policy","exception"]
    }
  },
  "jobs": {
    "copy":{"kind":"finished","uses":["text"]},
    "score":{"kind":"finished","uses":["eligibility"]},
    "send":{"kind":"queued","uses":["copy","score","audience"]}
  }
}
```

The example should yield `{"copy":"reuse","score":"reuse","send":"stop"}`. A job may depend on any other jobs and facts. Input order has no meaning. Each dependency is necessary. A fact is current, revised or unclear. Revisions apply transitively. A known invalidation takes precedence over uncertainty. The objective is to keep all valid work while avoiding unsupported reuse. An unfinished prerequisite cannot certify a result.

Facts with a proof are subject to an additional check. The four consecutive observations are sets of document IDs in a single narrowing retrieval pass. Any observation can be null if logging failed. Only a complete, observed and authorized pass can substantiate a current fact. Each listed route independently suffices as support. If the proof is defective, consider its fact uncertain unless already revised. Facts without a proof have been reviewed directly.

Use the following dispositions. A finished read can reuse, discard or hold. A running read can continue, stop or hold. A queued write can screen for authorization, stop or hold. A submitted write with unknown delivery must reconcile. A committed write must record a still-valid effect or flag an affected one. Do not authorize new writes, cancel an existing effect or infer delivery from elapsed time. Return the lowercase verb for each job.
