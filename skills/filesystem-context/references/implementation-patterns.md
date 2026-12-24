# File-backed context patterns

## Match the store to the reader

| Consumer | Persist | Return inline | End of life |
| --- | --- | --- | --- |
| Agent inspecting a command failure | Bounded capture of stdout and stderr with stream and exit metadata | Status, failing record and locator | After verification unless needed for audit |
| Parallel worker | Immutable input snapshot and worker-specific result | Task ID, input revision and output reference | After coordinator acceptance and required retention |
| Successor in a long research run | Current thread, evidence, decisions and append-only events | Objective, last verified state, unresolved question | Archive permitted evidence with the run |
| Skill selector | Reviewed skill descriptions and local resource paths | Name, selection condition and where to open it | Refresh the index on a reviewed package change |

For an artifact that must outlive its worker, confirm that storage survives worker termination. A path in an ephemeral sandbox can vanish at the exact boundary it was supposed to bridge.

## Implement capture and retrieval

1. Assign a private root for the run. The runtime assigns storage names within that root. Keep labels such as URLs, tool names and filenames in metadata. Enforce access in the file service or sandbox. Prevent untrusted writers from changing parent directories or links during resolution.
2. Bound capture by available space and allowed retention. If the command may stream indefinitely, use a bounded buffer with explicit gaps or rotate into numbered segments. Mark dropped ranges and partial records. Keep secrets out of both files and previews.
3. For shared files, write a temporary file in the destination directory. Flush and sync as required by the durability target, then replace the destination atomically. Serialize competing updates with a lock spanning the full read, modify and publish sequence. Atomic replacement alone cannot prevent lost updates. Publish the catalog entry after the artifact.
4. On read, check the consumer, requested run, artifact identity, revision, range and byte limit. Return the visible span, whether more follows and a continuation cursor bound to this revision. Cap bytes even for a line-based read because a single line may contain a large payload.
5. Log the reference, bytes read, retrieval failure and caller without copying private payloads into logs. Release the reference when the consumer finishes. A cleanup owner can then expire the artifact according to policy.

For a trusted, static text log, these reads show the intended interaction. Paths are relative to an already verified run root. Use the bounded reader above for uncontrolled inputs.

```sh
grep -n -F 'test_empty_header' workers/tests/a2/log-3.txt
sed -n '71,78p' workers/tests/a2/log-3.txt
```

## Bound a read that stops inside a record

Assume an immutable log segment contains a single large JSON record. A worker requests a line and reaches its byte allowance before the closing brace. Return a partial record with the exact source revision and a cursor to the next byte. Treat offsets as raw bytes. Decode at character boundaries or carry incomplete sequences across reads.

Recheck access on the next call. Resume only when the cursor still identifies the same artifact and the new range starts at the expected offset. If the source changed, return a stale-reference error and locate the original. If the reader cannot afford the remaining bytes, use a bounded extractor on the stored record and retain its source range. A partial parse cannot establish that a field is absent.

## Maintain a research thread

```text
runs/R8/
  THREAD.md
  sources/queue.jsonl
  sources/evidence/raw/
  evaluations/
  proposals/
  reports/
  logs/events.jsonl
```

The thread records the objective, current question, decisions and evidence locations. Record the plan generation, last verified event and format version so a reader can tell which changes the thread already includes. Validate the format on load and keep the last readable generation during a migration. Each event names its owner, source revision, outcome and check. Keep scratch notes outside auto-loaded instruction paths. A finding can propose a change to future guidance. Only a separate authorized review can activate it.

## Resume a partial handoff

Separate files a worker can write from the plan the coordinator owns. Assign each attempt a fresh output directory. Enforce this boundary in the runtime. A different directory name alone cannot prevent writes.

```text
R8/plan.json                          coordinator, current generation g4
R8/inputs/f20/                        read-only snapshot
R8/workers/tests/a2/log-3.txt         capture for attempt a2
R8/workers/tests/a2/result.json       published after the capture
R8/workers/review/a1/result.json      independent review
```

Suppose the coordinator restarts with the tests step marked `in_progress`. It finds this record at `workers/tests/a2/result.json` with a path relative to the attempt directory.

```json
{"run":"R8","job":"tests","attempt":"a2","input":"f20","exit":1,"artifact":"log-3.txt","lines":[71,78],"complete":true}
```

Here `complete` describes the capture. Exit 1 still reports a failed command.

| Observation on restart | Coordinator action |
| --- | --- |
| Current attempt, input f20, capture verified | Record the test failure once, link the assertion and continue diagnosis |
| Log exists without a published result | Treat the log as provisional. Check the worker or its completion record before assigning another attempt |
| Result claims completion but the bytes are missing | Keep the evidence gap visible. Recover the matching capture or request an authorized rerun |
| The plan now targets f21, or another attempt owns the step | Retain the old result for investigation under its original identity. Leave the current step unresolved |

Check the accepted attempt and plan generation again under the coordinator's write lock. If another coordinator has already recorded the same result, acknowledge it without advancing twice. If the records disagree, stop the affected merge. For a job that may have changed an external service, inspect its operation receipt separately. No local file can establish that an unacknowledged write did not occur.

## Search a changing log

Start with the producer, attempt and stream. Within that set, search for an exact test ID or error code. If only the symptom is known, use the source index to identify likely suites before scanning their output. Return bounded matches with neighboring lines and the source identity. Verify a candidate against the original capture before citing it.

Keep stream order within each capture. Inferring a global order across concurrent stdout and stderr requires a shared sequence or other evidence. If a stack trace spans segments, join contiguous ranges from the same attempt. A missing segment leaves the cause unresolved even when the final exception is visible.

## Check the local Python example

The bundled script demonstrates `ScratchPadManager.offload`, `ToolOutputHandler.process_output` and `AgentPlan.save`/`load` with a disposable directory. The estimate called `tokens_saved` is the approximate original size. For net savings, subtract the reference, preview, search traffic and subsequent reads using the target tokenizer.

The demo constructs strings in memory and previews their first lines. It has no redaction, resource quotas or shared-writer protocol. `AgentPlan.save` writes directly to its target. Use the publication procedure above for crash recovery. `current_step()` can return a blocked step, so check its status before dispatch. The demo's cleanup tracks files created by the current instance. A real run needs an ownership record that survives process exit. Keep plans separate from disposable outputs.

## Exercise failures

- Hide the decisive assertion beyond the preview. Can a fresh reader find the exact value without rereading the whole log?
- Rotate the log between search and read. Does the cursor fail explicitly?
- Give two workers the same tool label. Do both references still resolve to the intended bytes?
- Make the store unavailable. Does the caller preserve the failure status and avoid advertising a missing artifact?
- Expire one released file while another still has an active reader. Verify the active file and unrelated files survive.
