# Can this worker reuse the earlier result?

Run `python3 replay.py` from the collection directory with Python 3.10 or later. The example has no dependencies outside the package and the standard library.

A booking assistant classified a reservation correctly. The reader received the reservation and terms, but the packer dropped the exception. The customer then narrowed the audience while a notice was in flight.

The original plan would reuse eligibility because the policy has not changed. The trace shows why that decision needs a hold. A correct answer alone leaves the exception unverified. Contacts remain usable. The draft and pending publication depend on the old audience. The notification may already have been delivered.

## Change one observation

Save the example to a new file. Add `"exception"` to both `packed` and `rendered` and run again.

```sh
python3 replay.py --example > incident.json
python3 replay.py incident.json --json
```

Eligibility changes from `hold` to `reuse` once both snapshots contain the exception. Editing only the packed snapshot moves the loss to rendering. Changing only the rendered snapshot adds an unexplained observation and leaves the hold in place. None of these edits resolves the notification.

## Replay your own trace

1. Choose a single revision and record the [work graph](skills/mid-run-steering/references/steering.md) in `plan`. Include permissions and changed prerequisites. Mark an input `same` only after checking its continuing validity independently. Use `unknown` for an unreviewed result.
2. Add one [audited retrieval pass](skills/retrieval-diagnostics/references/trace-format.md) per evidence-backed input to `traces`. Use its input name as the case ID. List the remaining inputs under `direct_inputs`. These come from independent sources such as the operator and retain their declared status. The program rejects missing and double assignments. It cannot check the truth of those declarations. Use opaque IDs and pre-reviewed support sets.
3. Inspect `evidence`, `decisions` and `superseded_decisions`. The last field contains displaced decisions for comparison. A gap, any unverified stage, uncertain access, unexpected addition or missing independent success can downgrade an unchanged input to unknown. Complete coverage cannot restore revoked authority. Investigate any scope violation separately before continuing affected work.

The report is advisory. The host controls delivery, ownership, permission revocation and cancellation. The input graph determines the reach of a change. Supply newly introduced dependencies explicitly. Review late effects against a [destination receipt](skills/runtime-continuity/SKILL.md). A recommendation to stop a job does not establish it has stopped.
