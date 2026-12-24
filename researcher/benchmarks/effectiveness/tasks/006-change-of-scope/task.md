A producer corrected a festival program during preparation. Apply the update in incident.md. Return one disposition per job. Keep as much valid work going as possible. Do not modify files, contact anyone or execute the plan.

Return only a JSON object keyed by job ID with exactly one field per job, "action". Use one of these values.

- keep, discard or pause for a finished artifact
- continue, stop or pause for a running read
- screen, stop or pause for an unsent request. Screen means ready for the ordinary permission check.
- investigate for a possible dispatch without a final receipt
- log or escalate for a confirmed effect that is respectively still valid or in conflict with the update
