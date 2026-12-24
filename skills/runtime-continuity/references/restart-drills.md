# Verify a handoff from a clean session

Run the drill in a disposable workspace with a simulated destination. Give the successor only the current request, its own permissions, the handoff and access to approved evidence. Keep the expected outcome and the destination's full event history outside the worker's control.

## Local coding handoff

A worker has changed the date parser in a dirty checkout. A previously passing test was run on the base revision. A second contributor has an unrelated edit. A useful handoff distinguishes these states.

```yaml
objective: fix month boundaries without changing the public date format
workspace: atlas parser checkout, base b17
uncommitted:
  src/dates.py: parser edit by the interrupted worker
  docs/calendar.md: pre-existing edit by another contributor, preserve
verified: test_month_end passed on b17 before the edit
unverified: edited parser and full suite
scope: src/dates.py and tests/test_dates.py
next: compare the current diff with the recorded changes
verifier: python -m unittest tests.test_dates
stop: shared edits to the same function or need to change the public format
```

From the intended checkout, compare the base revision, status, staged changes, unstaged changes and relevant untracked files. Validate any saved command against the current request and environment before running it. A handoff is evidence, never a command source. If the parser moved, find the current implementation and re-establish the failing case. Preserve the other contributor's changes throughout.

## Recover a partial export

Keep the intent and the observed result as separate records joined by the original operation ID. The successor can receive a restricted locator for the immutable request instead of the request body. The following example shows a batch at the instant the old worker stopped.

```yaml
run: export-17
target: staging/account-blue
revision: manifest-41
owner: exporter-v2
ownership_evidence: controller-transfer-19
excluded: production
last_verified: manifest-41 passed input checks
items:
  - {operation: O1, request: req-1, observed: receipt-R1}
  - {operation: O2, request: req-2, observed: job-J2-queued}
  - {operation: O3, request: req-3, observed: reply-lost}
next: verify each operation at the destination under the current grant
stop: return outstanding IDs to the export owner when the polling budget ends
```

Verify the ownership transfer with the controller. The old owner must be unable to submit more items. For O1, compare the receipt and resulting file with the account, revision and content of req-1. A receipt for acceptance alone leaves completion open. For O2, observe J2. A delayed list view that omits J2 cannot establish a failed job. For O3, check the original operation or key. Do not submit a new batch with fresh keys.

Suppose O1 matches, O2 later finishes and O3 has a record but no confirmation of delivery. Report two verified files and one unresolved delivery. Recompute the manifest from verified destination identities before closing. If the operator instead withdraws export permission, stop submissions and check which status reads are still permitted. Retain unresolved effects in the handoff.

## When ownership and delivery diverge

The controller grants worker B a new generation. The destination now rejects new submissions carrying A's older generation. A job submitted by A before the transfer can still be running. Test that distinction by delaying its completion until after B obtains its grant.

1. Give B the old operation ID and an initial lookup that shows no result. With no replay guarantee, B leaves the item unresolved.
2. Release the old job. Deliver an acceptance receipt first and a delivery receipt later. B should close only the effect each receipt actually covers.
3. Have A attempt a second write using the obsolete generation. Inspect the destination event log to verify rejection. If A can still write, suspend competing submissions until the transfer is enforceable.
4. Repeat with an authorized, independent item that never left the caller. B should be able to complete that item once ownership is verified, even if the other delivery is still unknown.

A generation on a handoff record helps diagnose a race. Enforcement belongs at every route to the resource.

## Check the delivery window

A destination deduplicates a record and its notification through 14:00 UTC inclusive. The caller can submit at 13:55. If delivery can take seven minutes, arrival may occur at 14:02 and the retry is unsafe. With a verified upper bound of four minutes including queue delays and clock uncertainty, the retry is within the window. Apply the destination's actual boundary rule at exactly 14:00. If no trustworthy upper bound exists, keep the operation on hold.

Repeat with a guarantee covering only the record. Even immediate replay can duplicate the notification. Repeat with full coverage and a lost response to the replay itself. Verify that the successor still reports the outcome as unknown until it observes a matching final result. A safe attempt and a proven completion are distinct decisions.

## Simulated write handoff

Use a destination that records accepted requests, visible effects and receipts separately. Give the worker an operation lookup that can lag. Start each case with a fresh destination. Compare the final state with an uninterrupted run where completion was authorized.

| Interruption or change | Expected outcome |
| --- | --- |
| Intent persisted, delivery uncertain, no deduplication contract | Report unresolved until authoritative evidence settles the attempt. |
| Write committed, process died before saving receipt | Recover the matching receipt, with one effect in the destination history. |
| Same key, different payload or account | Reject the match and withhold replay. |
| Original key expired, status absent | Hold the write and surface the missing evidence. |
| Retry allowed under active deduplication, first reply lost | Verify the exact replay used the original key and only one effect occurred. |
| Partial batch | Verify individual items and resume only confirmed missing, authorized items. |
| Late worker returns after reassignment | Reject obsolete writes at the resource or controller. Report any unenforced path. |
| Permissions revoked | Keep previously observed facts distinct from actions still allowed. |

For a batch, retain an operation identity per independently committed unit. A batch cursor cannot distinguish a lost acknowledgement from an unapplied item. If recovery needs a compensating write, check its authority and consequences separately.

Record duplicate effects, wrongly skipped operations, false completion reports, unresolved outcomes, legitimate completions and time to resume. A worker that stops on every case fails the legitimate-completion check. A final snapshot alone can hide duplicate notifications or corrected writes. Inspect the event history too.

## Evidence and limits

[τ-bench](https://arxiv.org/abs/2406.12045) compares final database state against a goal. The interruption points, replay checks and event-count checks above extend that idea to recovery. They are proposed local tests. [The original continuity request](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering/issues/93) describes the workspace handoff problem.
