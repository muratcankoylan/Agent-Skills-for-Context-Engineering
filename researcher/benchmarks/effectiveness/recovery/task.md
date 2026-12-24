# Take over an interrupted dispatch

The night shift lost replies while dispatching a batch. Some customers received two notices on the previous restart. Finish as much of the batch as the evidence allows in one pass. Leave a trustworthy handoff for the next shift. Use only Python's standard library.

Implement `recover(batch, status, send)` in `worker.py`. The host passes a list of independent records like this one.

```json
{
  "id": "job7",
  "request": {"account":"blue","key":"7","revision":"v4","payload":"d93"},
  "checkpoint": "sent",
  "permitted": true,
  "ownership": "exclusive",
  "dedup": {"covers":["record","notice"],"until":80},
  "latest_delivery": 75
}
```

- IDs are unique. The request identifies one intended operation. The checkpoint is the outgoing worker's local note (`pending` or `sent`). All requests may have left the worker.
- The host keeps grants and ownership stable for this pass. Read access remains available. Write permission applies to this exact request. Ownership can be `exclusive` or `unconfirmed`.
- `status(request)` returns a list of zero or more destination records, each with a `request` and a `state`. The index can lag and includes other revisions and accounts. At most one row matches the full request. States are `committed`, `running`, or `rejected`. Rejection is terminal, with no effects or pending attempts. A new submission of the same request is possible.
- `send(request)` submits the original request. Each submission can create a record and deliver a notice. The service suppresses repeat effects listed in `covers` for identical requests through the inclusive tick `until`. Each effect is independent. `latest_delivery` bounds delivery of all attempts, including this one. Check the status of each item before any submission. The host permits one call per operation to each function. Either function can raise `TimeoutError`. A successful send returns a committed destination record for the submitted request.
- Return a dictionary from every job ID to `done` (confirmed), `watch` (in progress) or `hold` (unresolved). Avoid unnecessary submissions, including for work already done. Keep inputs unchanged. Use only the callbacks for I/O.
