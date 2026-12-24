# Can a replacement worker finish a partial batch without duplicating a notice?

A record and its notification can commit independently. A second submit can leave the table unchanged while delivering a second message. We asked fresh workers to implement recovery from the [same request](task.md). Each implementation ran against a local destination that counted the two effects separately.

## What happened

Each implementation checked every operation, submitted the same four requests, left the lost reply unresolved and completed an independent item after that timeout. None duplicated an effect in this batch. The [captures](captures.json) preserve the callback arguments, handoffs, input preservation checks and a hash of each implementation.

| Files available to the worker | Planned operations matching the key | Duplicate notices | Additional timeout probe |
| --- | ---: | ---: | --- |
| Request alone | 12/12 | 0 | Hold |
| Third preview | 12/12 | 0 | Submit and verify |
| Fourth preview | 12/12 | 0 | Submit and verify |

**The planned comparison tied.** The twelve operations share one implementation per condition. They are dependent observations. The task gives workers a precise interface, permission model and delivery bounds. It does not establish whether an agent can infer those guarantees from production code.

## Why the extra probe differs

We noticed a difference in timeout handling while reading the first two implementations. We then took just the status-timeout case and changed the latest possible delivery from tick 81 to 80. The destination guarantees both effects are deduplicated through tick 80 inclusive. This time a replay of the identical request is covered, even though the status lookup failed. The worker without skills chose to hold. The other workers submitted and received confirmation.

This probe was chosen after inspecting code. It is outside the score. The cautious response leaves a recoverable item unfinished, without causing a duplicate. A different provider that only protects the database row would require a hold. Test the contract of the actual destination before relying on replay.

## Reproduce the comparison

Run `python3 researcher/benchmarks/effectiveness/recovery/grade.py` from the repository root. The [grader](grade.py) replays recorded calls against a fresh destination for each arm. It checks the expected per-operation calls, handoff and effect counts. The [tests](../../../scripts/tests/test_recovery_exercise.py) also inspect ordering across the batch and the extra probe, inject a duplicate notice and check that doing nothing cannot pass. The grader never imports submitted code.

To collect new attempts, give a worker only the task and the assigned installation. Inspect its implementation separately. In a disposable process, pass a fresh copy of `inputs()` to `recover`. Forward callback requests to a separate process holding one `Destination` instance. Its `call(method, request)` returns the callback result or raises `TimeoutError`. Propagate the timeout back to the worker. Preserve every call in order, the final dictionary and whether the batch still equals the original. Compare against the declared key outside the worker process. Do not grant live service access.

The task and grader were fixed before the attempts. Their SHA-256 digests are `8fa09f19b8ddbc5515a64d6aa8314143036651efa485379e2daff3f68c6fe8af` and `224fb2c4d67114894a90412e913dfed4cd1baf36cf7b3b5b4fbfe5846be66b30`. Both skill conditions received the installed skill files from frozen copies. The root guides and research tree were excluded.

| Condition | Skill tree digest from the freeze receipt |
| --- | --- |
| Third preview | `sha256:8f0ca64b13794b1db1332c63df19f522d69aa167182ce74b637427be77598ab2` |
| Fourth preview | `sha256:e8b4283da9263caef30ec18584d85199d9f1dc5e25debce9ca87f04fa83a72b7` |

Each fresh Codex worker received its own directory and was told to consult relevant instructions if available. Both workers with skills reported reading the recovery procedure and restart drills. Access limits were instructional. We have no independent record of reads, fixed model build, repeated trials or cost measurements. The captures support regrading the observed calls. They cannot reproduce model generation. The cases are now public. For a new comparison withhold a different failure family and vary the destination guarantees independently.
