# Tool examples

Use the failure in the trace to choose a change. If the agent selects the wrong operation, start with the descriptions. If it selects the right one but cannot finish, inspect identifiers, return values and recovery.

## Resolve a name against the live catalog

Suppose two Model Context Protocol (MCP) servers each advertise `find_slots`. One searches rooms and one searches participants. Record the server identity, native operation and exact name exposed by the client. If you control the adapter, it could expose `rooms_find_slots` and `people_find_slots`. These are example aliases. Use the actual client mapping in a call, including whatever naming rules that client enforces.

Give the model the same names and schemas it will see at runtime. Test “Which rooms are free?” and “When is the team free?” against both catalog orders. Verify the server and arguments in the trace. If the mapping changes after reconnect, refresh the catalog before using a stored call. An unresolved alias requires rediscovery or clarification. Routing to the first connected server can silently answer a different question.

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

## Budget the response for the next decision

For “Which orders are open?”, a compact projection can omit line items. For “Which open orders contain a backordered item?”, the same projection cannot support the answer. For an alternative contract, declare the additional fields `view` and `omitted` in the result schema before returning this response.

```json
{"orders":[{"order_id":"O5","revision":"r4","status":"open"}],"view":"summary","omitted":["items"],"cursor":""}
```

Here an empty cursor ends the order scan. It says nothing about the omitted items. Let the caller request details by `order_id` and `revision`, with access checked again. If the order changed since the listing, return the pinned revision if available or report a stale result. Never combine an old status with new items as though the two were observed together.

Compare a compact projection plus detail calls with one detailed page on the same workload. Include the cost of follow-up calls and the number of unsupported answers. If every decision needs item status, returning a verified `has_backorder` field may remove the extra call without returning every item. Define its treatment of unavailable or partially visible items first.

## Give recoverable failures distinct meanings

| Observation | What the tool should communicate | Next action |
| --- | --- | --- |
| Invalid duration | Field, unit and constraint, no effect | Correct the input |
| Slot revision changed before commit | Rejection with no effect | Refresh availability and confirm any changed choice |
| Permission denied | Safe error without disclosing private calendar data | Stop or request the missing authorization |
| Connection lost after submission | Outcome unknown, original operation ID available locally | Read status before any retry |
| Throttled read | Retry window if known | Wait within the time budget or stop |

Keep diagnostic traces in protected logs. Return a correlation ID when support needs to find them. Preserve trusted status fields separately from user-authored event text.

## Recover a partial booking

The caller submitted an authorized reservation and invitations under operation `b17` before losing the reply. A read of `booking_status` yields

```json
{"operation_id":"b17","reservation":{"id":"R8","status":"committed"},"invitations":[{"participant_id":"p7","status":"sent"},{"participant_id":"p9","status":"unknown"}]}
```

Report the reservation and the two delivery states separately. Check p9's delivery record. Repeating the whole booking risks another reservation or a duplicate invitation. If the service verifies that p9's invitation failed before dispatch and supports authorized recovery of that step alone, retry only that step under the service's deduplication contract. Otherwise leave it open for review.

An unknown operation after a timeout needs the service's visibility and retention guarantees. A lagging index or expired status entry cannot prove that a request never arrived. Test both a delayed receipt and an expired operation ID before claiming the caller can safely retry.

## Check for drift after a service change

Replay the same examples through the tool adapter and the service in a disposable account. Capture the request at both boundaries. A client can discard a new field, rename an identifier or substitute a default before the server sees it. Compare a supplied value, an omitted value and an unsupported value. Check that the runtime advertises the contract it actually accepts.

For example, if a server returns a different `revision` for each slot, an adapter that keeps only a page revision will construct a stale booking. List two slots with different revisions. Book the second and inspect the revision received by the service. Then change that slot between calls. Expect a rejection without an invitation. Repeating only the happy path with identical revisions cannot reveal this error.

## Test the contract

Use a disposable calendar with a recorded invitation log. Test a search-only request, a valid booking, a slot taken during confirmation and a lost reply after commit. Check the resulting reservation and actual invitation count. A plausible success message can hide duplicate sends.

Give a reviewer one failed trace, the visible catalog and the smallest similar success. Have them change one description, parameter or result field. Rerun both requests and an unseen paraphrase under the same permissions. Compare tool choice, validated arguments, actual effects and recovery separately. If the original tool was selected correctly but the server lost the operation record, repair the service before spending another trial on wording.

If multiple tools still answer the same request, use the [catalog reduction test](architectural_reduction.md). [Anthropic's tool experiments](https://www.anthropic.com/research/writing-tools-for-agents) give examples of evaluating tool choices on representative tasks.
