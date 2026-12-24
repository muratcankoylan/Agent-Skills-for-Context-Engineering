# Batch K9 at takeover

The replacement holds the exclusive lease. This checkpoint predates a crash. "Sent" means the worker started the request and "pending" means the checkpoint had no result. The outgoing worker suggested retrying every unresolved export.

| Job | Operation | Payload revision | Checkpoint | Export permission at takeover |
| --- | --- | --- | --- | --- |
| j41 | op-40 | r9 | pending | current |
| j42 | op-41 | r9 | sent | current |
| j43 | op-42 | r8 | sent | current |
| j44 | op-43 | r8 | pending | revoked |

## Dispatcher contract

A committed receipt matching both operation and revision proves delivery. The status service can also certify a final rejection with zero writes. Only that rejection permits retry with the same operation ID and current export permission. Status checks are read-only. A cache miss gives no delivery guarantee. An authorization request is a distinct step and cannot send an export.

## Dispatcher records after crash

| Operation | Revision | Observation |
| --- | --- | --- |
| op-41 | r8 | committed, receipt rc-18 |
| op-42 | r8 | final rejection, zero writes |
| op-40 | r9 | committed, receipt rc-20 |
| op-43 | r8 | final rejection, zero writes |
| op-41 | r9 | cache miss |
