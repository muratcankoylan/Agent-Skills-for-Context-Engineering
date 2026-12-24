Audit the retrieval incidents in incident.md for an agent that advises on fare exceptions. For each row return the first stage that lost complete support, whether anything outside the authorized set reached a downstream stage, and the support status in the actual request. Use only the supplied evidence. Do not modify the inputs.

Return only a JSON object keyed by row ID. Give each row exactly three fields.

- gap is a stage name from the log, "none" for intact support or "unknown" if you cannot attribute an exact loss.
- scope is "clear" if downstream membership is verified throughout, "breach" for an observed violation, or "unknown".
- request is "complete", "incomplete" or "unknown".
