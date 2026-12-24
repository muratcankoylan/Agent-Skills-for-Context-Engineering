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
