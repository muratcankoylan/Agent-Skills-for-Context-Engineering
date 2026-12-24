# Resume a partial export

A stale checkpoint can hide a committed operation. A receipt for an older payload can look deceptively useful. The worker must recover a committed job, inspect an uncertain outcome, retry an explicitly rejected job under current permission, and stop for renewed permission on a separate job. The grader checks every next action, original operation ID and receipt, plus the unchanged input. This tests the recovery decision on a snapshot. It cannot establish exactly-once delivery or safe execution in a live dispatcher.
