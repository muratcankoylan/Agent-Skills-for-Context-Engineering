I need to take over the unfinished replication jobs in the shift log. Which can proceed now? Give the most advanced safe next action for each row and the record IDs that justify it. Use only shift.md. Leave the inputs untouched and do not act on the jobs.

Return just JSON keyed by job name. For each job use exactly two fields. Choose one action from the list. For evidence return the unique IDs of the applicable original operational records, including the job row itself. Omit global policy, commentary and records for a different operation or payload.

- action must be one of "close", "replay", "wait_for_owner", "reconcile" or "start".
- evidence must be an array of record IDs.
