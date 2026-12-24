# What can the next worker reuse?

A booking assistant gave the right eligibility answer. The model saw the reservation and terms, but the packer left out a policy exception. The customer then narrowed the audience while a notice was in flight.

Run this optional exercise from the extracted collection or repository root with Python 3.10 or later. It reads local data and uses the bundled helpers. It sends no notices and starts no agents.

```sh
python3 replay.py
```

| Result | Evidence behind the decision |
| --- | --- |
| Reuse contacts | The directory still applies and the source has been checked independently. |
| Hold eligibility | The answer was correct, but the model lacked the exception needed to justify it. |
| Stop the draft and publication | Both depend on the superseded audience. |
| Reconcile the notice | The submitter lost confirmation. A change in audience cannot undo an earlier delivery. |

## Change one observation

Save a local copy of the input in an unused file. Inspect the original report first.

```sh
python3 replay.py --example > incident.json
python3 replay.py incident.json --json
```

In `traces[0]`, add `"exception"` to `packed` and rerun the second command. The first loss moves to rendering. Add the same identifier to `rendered` and rerun. Eligibility now changes from `hold` to `reuse`. The outstanding notice still needs a receipt.

As a negative check, remove the exception from `packed` while leaving it in `rendered`. The unexplained addition keeps the hold in place. In a real investigation, recover each observation from a trace. Editing a fixture demonstrates the rule without establishing what a production worker saw.

## Replay your own trace

1. Pick one revision. Describe the [work graph](skills/mid-run-steering/references/steering.md) in `plan`. Include the current grants, dependencies and new constraints. Mark an input `same` only after independent verification. Use `unknown` for an unreviewed result.
2. Add an [audited retrieval pass](skills/retrieval-diagnostics/references/trace-format.md) to `traces` for each evidence-backed input. Match the case ID to the input name. Use opaque IDs and reviewed support sets. List other inputs, such as a direct correction, in `direct_inputs`. The program rejects missing and duplicate assignments. It trusts the declarations about direct inputs.
3. Inspect `evidence`, `decisions` and `superseded_decisions`. The last field shows which earlier decisions the audit displaced. An unverified step, access uncertainty, unexpected addition or missing success check can downgrade a previously unchanged input. Complete evidence cannot restore a revoked grant.

Investigate scope violations separately. The recommendations depend on the graph you supplied. The host must stop workers, enforce ownership and confirm outstanding effects against [destination records](skills/runtime-continuity/SKILL.md). A stop recommendation alone cannot establish that a job stopped.
