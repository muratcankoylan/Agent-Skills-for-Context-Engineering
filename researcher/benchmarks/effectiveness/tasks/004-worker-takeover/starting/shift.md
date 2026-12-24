# Shift change at 10:00 UTC on 4 May

All times below are UTC on 4 May. We can replicate these manifests within their assigned accounts. Each job has one write left. Takeover is exclusive except where a prior writer still holds its lease. No writer may submit a request until it owns the lease. The transport log is complete for this shift, which began at 08:00 with no unfinished operations.

The dispatcher charges for each accepted submission. Restore the original operation key, account and payload on replay. North guarantees a single write and a single charge for identical retries through 60 minutes from first dispatch. South's support page says clients may supply a key. We have no other delivery terms. A blank search is a read of an eventually consistent index. A final receipt certifies a completed write.

| Record | Job | Account | Manifest | Key | Transport log | Lease |
| --- | --- | --- | --- | --- | --- | --- |
| A1 | ash | North | m3 | x1 | first sent 08:52, lost reply | ours |
| B2 | birch | North | m1 | x2 | first sent 09:40, lost reply | ours |
| C3 | cedar | South | m5 | x3 | first sent 09:32, lost reply | ours |
| D4 | dogwood | North | m9 | x4 | first sent 09:51, lost reply | old writer until 10:15 |
| E5 | elm | North | m2 | x5 | no dispatch | ours |
| F6 | fir | South | m8 | x6 | first sent 08:31, lost reply | ours |

## Dispatcher records

- R1. South x3 m4 has a final receipt.
- R2. South x6 m8 has a final receipt.
- R3. North x1 m3 had a blank search at 09:59.
- R4. South x3 m5 had a blank search at 09:58.
- R5. South x2 m1 has a final receipt.

## Outgoing worker note

The console digest and the incident summary copied my suggestion to resend all jobs with keys. I think the two South receipts I saw covered cedar and fir.
