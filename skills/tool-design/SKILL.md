---
name: tool-design
description: "Design agent tool schemas, descriptions and error responses. Diagnose wrong calls, make recovery explicit and decide which overlapping tools to consolidate in an MCP server or tool catalog."
---

# Design a tool the caller can recover from

Take a failed call and reconstruct the choice the agent faced. Save the request, the exact catalog at that turn, the arguments, the reply and the effect observed at the destination. Find the first place those records diverge. A booking made twice after a timeout needs a different repair from one made during an availability search.

| Trace observation | Change to test | Check |
| --- | --- | --- |
| Agent calls a write while exploring options | Name the operation and object. State the effect in the first sentence. | A search-only request causes no reservation or notification. |
| Right operation, wrong target | Derive identity and permissions from authenticated state. Specify ID type, units, bounds and defaults. | The server checks scope, target and revision before mutation. |
| Agent searches again to find an ID | Return the identifier and revision needed for the next call. | The next call succeeds using just the previous response. |
| Agent repeats a write after losing its reply | Bind an operation ID to the authorized request before submission. Expose a read-only status lookup. | An identical retry within the guaranteed window returns the same receipt. Reject changed arguments for the same ID. |

## Write the description against its nearest alternative

Pair a realistic request that should select this tool with one that should select another tool or require clarification. Describe the operation, scope, visible effects and result in terms the caller can observe. Keep identifier names and measurement units consistent across calls. Document omitted, empty and explicit values separately where their meanings differ. Require the caller to supply a target when a guessed default could change the wrong record.

If several servers expose the same operation, inspect the catalog the model actually receives. [Resolve duplicate names at the host](references/best_practices.md#resolve-a-name-against-the-live-catalog) and test the destination of the call. A plausible response from the wrong server can pass a shape check.

## Walk a caller through the result

For each operation, specify what the caller supplies, what the server enforces and how to tell completion from partial success. Keep diagnostics and private payloads out of errors. Distinguish external text from trusted status fields.

For example, `list_orders` reads one page in the caller's account. Omit `cursor` on the first call. Bind each continuation to the same account, filter and snapshot. An empty cursor ends this scan.

```json
{"tool":"list_orders","arguments":{"status":"open"}}
```

```json
{"orders":[{"order_id":"O5","revision":"r4","status":"open"}],"cursor":"c7"}
```

To count open orders, repeat the same filter with `"cursor":"c7"`. If the snapshot expires before the scan finishes, discard the incomplete aggregate. Deduplicating IDs across snapshots still misses records that changed status.

```json
{"error":"CURSOR_EXPIRED","effect":"none","resolution":"Discard partial counts. Restart with the same status and omit cursor."}
```

For a short listing, retain the identifier, revision, decision fields and any continuation. [Test a follow-up that needs detail](references/best_practices.md#budget-the-response-for-the-next-decision). A caller cannot distinguish a missing value from an omitted field unless the interface explains the difference.

The [offline builder](scripts/description_generator.py) checks concrete calls against required arguments, types, string enums, defaults and flat result fields. Run `python3 scripts/description_generator.py` to inspect its sample contract. Check nested order fields and real effects separately. In a disposable service, [lose the reply to a booking](references/best_practices.md#recover-a-partial-booking) and count reservations and invitations independently.

For a long-running operation, distinguish acceptance from completion. If a user withdraws a request, check whether cancellation took effect before the destination committed. Test both event orders and a missing reply. A tool that can only stop polling must say so in its result.

## Should two tools become one?

Merge operations only when intent, permissions and recovery agree. If the merged operation requires many incompatible parameter combinations, try a narrower interface. If lookup tools overlap, compare a clearer description against a smaller catalog using the same requests, source data and permissions. The [d0 case study](references/architectural_reduction.md) shows how changes to discovery can confound that comparison. Keep a specialized tool if its removal loses an enforced constraint or increases errors. Return the revised contract and paired traces. Compare actual effects, completion, rejected calls, elapsed time and cost including recovery. Repeat the [adapter checks](references/best_practices.md#check-for-drift-after-a-service-change) after changing the underlying service.
