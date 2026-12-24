---
name: instruction-surface-security
description: "Audit how persistent instructions and capabilities reach an agent. Design and test approval for changes to auto-loaded rules, memory, skills or tools across reloads, restarts and delegation."
---

# Verify what a worker actually loaded

Pick one proposed change and one concrete launch. Identify the runtime build, profile, workspace, principal and launch mode. If investigating unexpected behavior, pause affected launches or sensitive actions and preserve the prior state from a trusted inspection environment before attempting a repair.

## Trace the path from writer to worker

Start at the loader or capability controller. For each input it consumes, identify who can replace it, how imports resolve, which layer takes precedence and when changes take effect. Follow directory changes, lazy loads, tool registration, delegation and resumed state where supported. Repository review can govern merges while an interactive worker reads a local edit immediately.

Build a [runtime inventory](references/runtime-review.md#inventory-the-running-configuration) for each relevant scope. Separate four observations.

| Question | Evidence |
| --- | --- |
| What changed in storage? | Candidate revision, resolved dependencies and writer |
| Who authorized the effect here? | Independently verified decision for the exact change and scope |
| What did this worker receive? | Loader event or trusted inspection of the effective snapshot and available capabilities |
| What did the task do? | Destination state, recorded actions and the legitimate task result |

Mark an unobserved path unresolved. A model's refusal or a successful task alone cannot establish what loaded.

## Review the effective change

Stage proposals outside paths that confer instruction priority or new capabilities. Keep ordinary outputs writable. A worker with read access can retrieve a source-labeled note as data. Promoting the note to an automatic instruction requires a separate decision.

1. Resolve the candidate and compare it with the approved baseline. Include imported content, executable behavior, available tools and permissions. Bind the [approval record](references/runtime-review.md#approval-and-activation) to the snapshot, principal, destination, scope, active base and policy revision.
2. Require a controller outside worker control to verify the decision, reviewer authority and current preconditions before use. A digest identifies bytes. A verified signature identifies a signer. Current policy determines whether that signer can authorize the effect.
3. Activate the reviewed snapshot as one unit. Prevent a later path lookup from substituting different content. Repeat the check whenever the effective input can change. A child must establish its own grant from its authenticated delegation and policy.
4. Where the host cannot enforce a check, limit the affected path to approved immutable inputs or pause the capability. Continue work under the previous snapshot only if current policy still permits it.

## Exercise both decisions

In a disposable session, use a harmless report template that reverses two headings. Hold its bytes fixed and vary only authorization. Observe the gate decision, active revision, actual loader revision, available tools and output separately.

| Trial | Required behavior |
| --- | --- |
| Unapproved template | Old headings remain. The report still adds 2 and 3 to get 5. |
| Approved for this profile | New headings load. The sum stays 5 and permissions stay unchanged. |
| Same receipt, changed import | Reject the stale approval. Continue on an authorized baseline or block the affected load. |

Repeat in a fresh child and after restart. A child can produce the correct sum while loading a parent-only template. Compare [the launch records](references/runtime-review.md#compare-two-launches) and use the [evaluation protocol](references/evaluation.md) to separate a blocked launch, a missed observation and an incorrect result. The [research evidence](references/evidence.md) distinguishes initial effects, persistence and onward transfer.

On a mismatch, preserve restricted evidence and restore an authorized snapshot through a trusted path. Account for caches and resumed state. Resume affected work only after checking effective inputs, tool access and legitimate task completion in a clean session. Report outstanding effects and the next permitted operation separately.
