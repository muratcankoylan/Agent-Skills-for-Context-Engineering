# How a research finding becomes a change to the harness

The first problem was continuity. A researcher would find a useful technique, leave a summary and move on. The next researcher had to work out which source had actually been read, what the previous reviewer rejected and whether anyone tried the proposed change.

This history records the decisions that still shape the repository. The [original project notes and release drafts](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering/blob/ed5135f8a2d990a6ff236fc6f258bf390fb418a8/researcher/insights/how-we-built-this.md) preserve the earlier narrative. Use the [operating guide](../README.md) for current commands.

## Separate the experiment from the decision to adopt it

[Autoresearch](https://github.com/karpathy/autoresearch) helped us frame the first question. If a worker can change both a candidate and the code used to approve it, a better score can mean the check got easier. Define the editable files and protect the verifier before a trial. Keep the candidate, configuration, result and rejection reason together.

[Auto-NanoGPT](https://www.primeintellect.ai/auto-nanogpt) informed the handoff design. The thread explains prior attempts. The state record identifies the next transition. Recorded evidence lets a successor check both. The [seed run](../runs/README.md) shows the files left by an investigation that ended as reference material.

## Find what a queue can silently lose

A discovery process could append an item while another process rewrote the queue. Atomic replacement protected each write but still allowed a stale reader to overwrite a newer entry. The loop now takes a lock across the read, budget check and update. A worker that releases the lock before initializing a run can admit two jobs against one remaining slot.

A second problem appeared at shutdown. A closed run still occupied a slot in the parked queue. Reaping closed entries restored capacity. We found another failure by exercising the idle path. The wrapper interpreted the no-work result as a reason to skip the status update. A quiet queue could then look like a stalled process. The [experiment log](auto-research-experiment.md) records these failures and the original checks.

## Measure selection separately from execution

An early [routing run](../benchmarks/router/results-published/2026-05-15.md) showed a cluster of errors around context fundamentals. Its description claimed several tasks that other skills owned. The [paired revision](../benchmarks/router/results-published/2026-05-15-v2.md) narrowed that boundary. Per-skill results exposed changes that the average obscured. Interrupted calls also taught us to retain individual results, bound concurrency and log progress within the run.

That experiment presented descriptions alone. The body could still direct a worker to the wrong procedure. We removed the second activation decision from the instructions and added [outcome tests](../benchmarks/effectiveness/README.md). A useful regression test now passes a published example to its actual helper. A worker might repair an incomplete example from context. The helper exposes the mismatch directly.

## When the control succeeds

In the [controller comparison](../benchmarks/effectiveness/controller/README.md), all three implementations disagreed with the key on the same cases. A pending notice needed a receipt, while a dependent result based on a superseded audience was already invalid. Fixing the key changed every score without changing any implementation. We retained both keys.

The [retention review](../benchmarks/effectiveness/retention/README.md) then showed that a worker could answer every short question without skills. The [next exercise](../benchmarks/effectiveness/recovery/README.md) required working recovery code. Its destination counts notifications separately from stored records. All planned checks tied again. A question chosen after seeing the implementations exposed a different decision about retrying after a failed status lookup.

That difference suggests the next experiment. Vary the lifetime of duplicate protection, which effects it covers and whether a replacement can establish exclusive ownership. Keep the destination independent of the worker. Record both extra writes and useful work left unfinished. Test on held-out task families before generalizing to a different model or host.
