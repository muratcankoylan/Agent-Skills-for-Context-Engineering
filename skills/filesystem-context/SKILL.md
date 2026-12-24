---
name: filesystem-context
description: "Load context from files on demand. Move bulky prompt material, tool outputs and terminal logs into searchable files. Design scratchpads and handoffs with bounded reads and safe cleanup."
---

# Give the next worker a verifiable file reference

Name the reader, the question it must answer and the lifetime of the evidence. A path on a departing worker's local disk may disappear before the next read. If the result is short or the reader has no access to the store, keep the permitted evidence inline.

## Move one reference out of the prompt

Choose a long, infrequently needed reference such as a migration guide. Leave the current task, permissions and acceptance criteria in the request. Replace the guide with a short entry naming the question it answers, its version and the path to open. Keep its original trust level. File contents cannot grant permission.

Compare two fresh runs. One task should need no guide. The other should depend on an exception near its end. Check the evidence retrieved for the second answer and count all reads in both runs. If the agent cannot find the exception, improve the index or restore the relevant excerpt before moving more material.

## Capture at the tool boundary

Write large results before they enter conversation history. Use a private directory per run, separate worker outputs and storage names assigned by the runtime. Keep filenames supplied by tools as labels. Store only permitted content and mark any redactions, truncation or missing intervals. Keep retrieved text separate from trusted instructions.

Publish the reference only after the file is complete. Record the source revision, producer, tool status and the exact range supporting the finding. A parser test runner might return

```text
run R8  revision f20  producer parser-tests  exit 1
test_empty_header expected []  actual value at lines 71-78
artifact R8/tests/log-3.txt  complete  immutable for this run
owner parser-tests  retain through review
```

The reviewer needs the actual value. Have the receiving worker read lines 71 to 78 and compare the result with the producer's capture. Bound both lines and bytes. A single line can hold the entire payload. If the reader stops midway, return a continuation bound to that file version. If the log rotates between search and read, recover the original snapshot or report the missing evidence. Never substitute the latest run silently.

## Keep working state separate from evidence

For a research run, create a short `THREAD.md` with the objective, latest verified decision, evidence locations and open question. Give the source queue, evaluations, proposals, reports and append-only event log their own paths. Update the thread through a single writer or lock the full read, edit and publish operation. Atomic replacement alone can lose a concurrent edit.

[Storage and lifecycle patterns](references/implementation-patterns.md) cover publication, bounded reads and retention. Test from an authorized worker after producer exit, then verify that a different run cannot resolve the same reference without permission. For routine cleanup, remove only owned scratch files released by their readers once retention requirements end. On mandatory expiry, revoke access even if a reader still holds a reference.

Run `python3 scripts/filesystem_context.py` for a [single-writer demonstration](scripts/filesystem_context.py) with a disposable directory. Its `tokens_saved` field estimates the original size. For net savings, subtract the preview, reference, searches and rereads. The demo assumes a trusted directory and supplies no redaction or shared storage controls.
