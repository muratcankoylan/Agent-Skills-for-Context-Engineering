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

1. Assign a private root for the run. The producer controls storage names. Keep labels such as URLs, tool names and filenames in metadata. Enforce access in the file service or sandbox. Prevent untrusted writers from changing parent directories or links during resolution.
2. Bound capture by available space and allowed retention. If the command may stream indefinitely, use a bounded buffer with explicit gaps or rotate into numbered segments. Mark dropped ranges and partial records. Keep secrets out of both files and previews.
3. For shared files, write a temporary file in the destination directory. Flush and sync as required by the durability target, then replace the destination atomically. Serialize competing updates with a lock spanning the full read, modify and publish sequence. Atomic replacement alone cannot prevent lost updates. Publish the catalog entry after the artifact.
4. On read, check the consumer, requested run, artifact identity, revision, range and byte limit. Return the visible span, whether more follows and a continuation cursor bound to this revision. Cap bytes even for a line-based read because a single line may contain a large payload.
5. Log the reference, bytes read, retrieval failure and caller without copying private payloads into logs. Release the reference when the consumer finishes. A cleanup owner can then expire the artifact according to policy.

For a trusted, static text log, these reads show the intended interaction. Paths are relative to an already verified run root. Use the bounded reader above for uncontrolled inputs.

```sh
grep -n -F 'test_empty_header' tests/log-3.txt
sed -n '71,78p' tests/log-3.txt
```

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

The thread records the objective, current question, decisions and evidence locations. Each event names its owner, source revision, outcome and check. Keep scratch notes outside auto-loaded instruction paths. A finding can propose a change to future guidance. Only a separate authorized review can activate it.

## Check the local Python example

The bundled script demonstrates `ScratchPadManager.offload`, `ToolOutputHandler.process_output` and `AgentPlan.save`/`load` with a disposable directory. The estimate called `tokens_saved` is the approximate original size. For net savings, subtract the reference, preview, search traffic and subsequent reads using the target tokenizer.

The demo constructs strings in memory and previews their first lines. It has no redaction, resource quotas or shared-writer protocol. Its cleanup tracks files created by the current instance. A real run needs an ownership record that survives process exit. Keep plans separate from disposable outputs.

## Exercise failures

- Hide the decisive assertion beyond the preview. Can a fresh reader find the exact value without rereading the whole log?
- Rotate the log between search and read. Does the cursor fail explicitly?
- Give two workers the same tool label. Do both references still resolve to the intended bytes?
- Make the store unavailable. Does the caller preserve the failure status and avoid advertising a missing artifact?
- Expire one released file while another still has an active reader. Verify the active file and unrelated files survive.
