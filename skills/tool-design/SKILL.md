---
name: tool-design
description: "Design agent tool schemas, descriptions and error responses. Diagnose wrong calls, make recovery explicit and decide which overlapping tools to consolidate in an MCP server or tool catalog."
---

# Design a tool around the caller's decision

Inspect the user's request, the tools visible at that turn, the attempted arguments and the actual result. Locate the first decision the interface made difficult. Replay it with a nearby request where the correct choice differs.

| Trace observation | Change to test | Check |
| --- | --- | --- |
| Agent calls a write while exploring options | Name the operation and object. State the effect in the first sentence. | A search-only request causes no reservation or notification. |
| Right operation, wrong target | Derive identity and permissions from authenticated state. Specify ID type, units, bounds and defaults. | The server checks scope, target and revision before mutation. |
| Agent searches again to find an ID | Return the identifier and revision needed for the next call. | The next call succeeds using just the previous response. |
| Agent repeats a write after losing its reply | Bind an operation ID to the authorized request before submission. Expose a read-only status lookup. | An identical retry within the guaranteed window returns the same receipt. Reject changed arguments for the same ID. |

## Make the next call unambiguous

For each operation, specify what the caller supplies, what the server enforces and how to tell completion from partial success. Keep diagnostics and private payloads out of errors. Distinguish external text from trusted status fields.

For example, `list_orders` reads one page in the caller's account. Omit `cursor` on the first call. Bind each continuation to the same account, filter and snapshot. An empty cursor ends this scan.

```json
{"tool":"list_orders","arguments":{"status":"open"}}
```

```json
{"orders":[{"order_id":"O5"}],"cursor":"c7"}
```

If `c7` expires while computing a total, the caller must discard the incomplete aggregate. Deduplicating IDs across snapshots still misses records that changed status.

```json
{"error":"CURSOR_EXPIRED","effect":"none","resolution":"Discard partial counts. Restart with the same status and omit cursor."}
```

The [offline builder](scripts/description_generator.py) checks concrete calls against required arguments, types, string enums, defaults and flat result fields. Run `python3 scripts/description_generator.py` to inspect its sample contract. Use a disposable service to test effects, including [a lost booking reply](references/best_practices.md). Count reservations and invitations independently.

For a long-running operation, distinguish acceptance from completion. If a user withdraws a request, check whether cancellation took effect before the destination committed. Test both event orders and a missing reply. A tool that can only stop polling must say so in its result.

## Should two tools become one?

Merge operations only when intent, permissions and recovery agree. If lookup tools overlap, compare a clearer description against a smaller catalog using the same requests, source data and permissions. The [d0 case study](references/architectural_reduction.md) shows how changes to discovery can confound that comparison. Keep a specialized tool if its removal loses an enforced constraint or increases errors. Report completion, rejected calls, elapsed time and cost across all attempts.
