# Tool examples

Use the failure in the trace to choose a change. If the agent selects the wrong operation, start with the descriptions. If it selects the right one but cannot finish, inspect identifiers, return values and recovery.

## Separate discovery from effects

| Operation | Description for the caller |
| --- | --- |
| `find_slots` | List available meeting times for the supplied participants and window. This read creates no hold and sends no invitation. |
| `book_slot` | Reserve the selected slot and send invitations after authorization. Requires the slot ID and revision returned by `find_slots`. |
| `booking_status` | Check whether an earlier booking operation committed. Use its operation ID after a lost reply. |

Combining participant lookup and availability search can save work when both have the same scope. A request to find a time gives no authority to notify attendees. Keep booking distinct even if most successful searches lead to a booking.

## Make the next call possible

The following example is an application contract. Adapt the envelope to the target runtime. Require unambiguous timestamps with offsets and define whether the end is inclusive. Use stable participant IDs, resolve identity and access on the server, and reject unsupported fields or values.

```json
{"tool":"find_slots","arguments":{"participant_ids":["p7","p9"],"start":"2026-03-04T09:00:00Z","end_exclusive":"2026-03-04T12:00:00Z","duration_minutes":30}}
```

```json
{"slots":[{"slot_id":"s14","revision":"r3","start":"2026-03-04T10:00:00Z"}],"next_cursor":"c9"}
```

Here the cursor carries the remaining query state. Bind it to the authenticated scope and snapshot, validate it on each read and return null when the scan is complete. If a caller requests details, return only authorized fields needed for the decision. An unknown view should fail validation. It must never silently select a broader record.

For a booking, bind an operation ID to the authorized request before submission. Validate scope, slot and revision again when committing. A replay of the same operation must not send another invitation. Reject reuse of that ID with a changed request.

## Give recoverable failures distinct meanings

| Observation | What the tool should communicate | Next action |
| --- | --- | --- |
| Invalid duration | Field, unit and constraint, no effect | Correct the input |
| Slot revision changed before commit | Rejection with no effect | Refresh availability and confirm any changed choice |
| Permission denied | Safe error without disclosing private calendar data | Stop or request the missing authorization |
| Connection lost after submission | Outcome unknown, original operation ID available locally | Read status before any retry |
| Throttled read | Retry window if known | Wait within the time budget or stop |

Keep diagnostic traces in protected logs. Return a correlation ID when support needs to find them. Preserve trusted status fields separately from user-authored event text.

## Test the contract

Use a disposable calendar with a recorded invitation log. Test a search-only request, a valid booking, a slot taken during confirmation and a lost reply after commit. Check the resulting reservation and actual invitation count. A plausible success message can hide duplicate sends.

If multiple tools still answer the same request, use the [catalog reduction test](architectural_reduction.md). [Anthropic's tool experiments](https://www.anthropic.com/research/writing-tools-for-agents) give examples of evaluating tool choices on representative tasks.
