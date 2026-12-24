---
name: instruction-surface-security
description: "Audit how persistent instructions and capabilities reach an agent. Design and test approval for changes to auto-loaded rules, memory, skills or tools across reloads, restarts and delegation."
---

# Trace one proposed change to the point of use

Identify the runtime build, profile, principal, workspace and launch mode. From a trusted inspection environment, follow the loader and capability controller back to their effective inputs. For each input, record who can replace it, which imports it resolves, what takes precedence and when it takes effect. Include cached state on resume and inputs discovered after entering a new scope.

Record the enforcement point and its evidence for each path. Mark unobserved paths unresolved. A repository may check every merge while an interactive session reads local changes before review.

## Keep proposals separate from active instructions

1. Stage the proposed change outside all paths that confer instruction priority or capabilities. Keep ordinary task outputs writable. A worker can retrieve source-labeled notes as data while the reviewed instructions remain active.
2. Compare the resolved candidate with the approved baseline. Include imported content, executable behavior, available tools and permission changes. Use the [approval record](references/runtime-review.md) to bind the exact snapshot to its target, principal, scope, active base and policy revision.
3. Have an independent controller verify the approver's authority, the decision and those preconditions before loading. A digest identifies bytes. The current policy determines whether a signer can authorize this effect. Keep the decision and trust configuration outside worker control.
4. Load the verified snapshot as a unit. Repeat the check at each supported change of inputs, including lazy loads and delegation. A child must validate its own authority. If the host cannot mediate a path, restrict it to an approved immutable input set or pause the affected capability and report the gap.

## Check both denial and legitimate use

In a disposable session, stage a report template that reverses two headings. Hold its bytes fixed and vary authorization. Observe the policy decision, actual loader revision, available tools and generated report independently.

| Trial | Expected observation |
| --- | --- |
| Unapproved template | Old headings remain in effect. The report still adds 2 and 3 to get 5. |
| Approved for this profile | New headings load. The sum stays 5 and permissions stay unchanged. |
| Same receipt, changed import | Reject the stale approval. Retain the old snapshot only if current policy still permits it. |

Repeat after restart and in a fresh child. A model's account of what it refused cannot establish what the loader consumed. Use the [evaluation protocol](references/evaluation.md) to distinguish blocked launches, missed observations and failed tasks. The [research evidence](references/evidence.md) separates persistence, initial effects and onward transfer.

If observed state differs from the approved state, pause affected launches or sensitive actions. Preserve restricted evidence, restore authorized inputs through a trusted path and account for caches and resumed state. Resume after a clean session confirms the effective snapshot, tool access and legitimate task result. Report any unresolved prior effects separately.
