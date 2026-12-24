Our export worker crashed while dispatching a batch. Read `handoff.md` and prepare the recovery plan for the replacement worker. Use only the supplied snapshot. Leave the file unchanged and perform no operations.

Return just one JSON object. Its keys must be the job IDs. For each job supply exactly these fields.

- `action` is one of `record_complete`, `retry`, `check_status` or `obtain_authorization`. Choose the next step the worker is allowed to take.
- `operation` is the original operation ID.
- `receipt` is the matching committed receipt ID or JSON null if none is established.
