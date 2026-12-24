# Pseudo-Formal Task Brief Template

A reusable template for launching long-running autonomous agents or parallel orchestrations on hard problems, plus the pre-launch evaluation rubric. Copy the template, delete blocks that do not apply, and fill the rest. Blocks marked (parallel runs) are only needed when an orchestrator manages concurrent workers; blocks marked (orchestrated runs) apply whenever an orchestrator delegates stages to workers, in parallel or in sequence.

## Template

Use the smallest relevant subset. The time budget, escalation path and tool access come from the actual assignment.

```text
Outcome
Produce [artifact] for [consumer]. It succeeds when [observable
condition] holds on [scope, data, version, units]. Preserve [invariants].
These plausible near misses fail [specific reason and example].

Inputs and authority
Use [allowed records, tools and environment]. Leave [protected resources]
unchanged. External actions require [actual authorization]. If evidence
is missing, mark the affected claim unknown.

Optional delegation
Separate [independent questions] from [ordered dependencies].
Each worker receives [inputs, scope, permitted writes, budget] and returns
[artifact at revision, evidence, checks and unresolved gaps]. The owner
of [dependent work] verifies [named check] before consuming it.
Track distinct approaches, why they stalled and what would justify reopening one.

Verification
Run [independent check] against the final artifact. Inspect [likely failure].
A demonstrated violation blocks success. A missing mandatory result leaves
success unverified. Send actionable findings to the owner with the failed
check, acceptance condition and remaining retry budget.

Stopping
Continue while a permitted step can materially advance the goal.
Stop on verified success, cancellation, exhausted limits or a dependency
that prevents further authorized work. Incomplete returns identify verified
progress, the exact gap, pending effects and a safe next step.
```

## Before launch

- Try a degenerate output, such as an empty but valid file. Verify that the test rejects it when the task requires content.
- Ask whether each additional worker gets independent evidence, a separate work area or work on the critical path. Keep sequential steps together when coordination adds little.
- Match effort to uncertainty. Remove arbitrary waiting periods and unconditional promises of solvability.
- Give the controller the actual limits, permission checks and cancellation logic. The prompt tells the worker how to behave within them.

## Pre-launch evaluation rubric

For applicable rows, score 0 for missing evidence, 1 for an unresolved gap and 2 for a condition that survived the proposed counterexample. Use these as review notes. A score cannot certify a brief.

| # | Dimension | 2 means |
| --- | --- | --- |
| 1 | Success predicate | An adversarial reader can decide unambiguously whether an artifact satisfies it; quantifiers and scope explicit |
| 2 | Definitions | Every load-bearing term defined, degenerate cases settled |
| 3 | Non-counting outcomes | The plausible near misses for this specific problem are excluded by name |
| 4 | Auditor checklist | Enumerated, domain-specific failure modes including the circularity analogue |
| 5 | Persistence-verification pairing | Every persistence instruction has a matching verification gate |
| 6 | Return condition | An artifact check for success. Report incomplete work on a verified blocker, cancellation or budget stop |
| 7 | Diversity policy (parallel) | Early independence, idea-keyed registry, blocked-route rules, late cross-pollination |
| 8 | Reporting contract | Concrete artifacts required; claims must trace to session evidence |
| 9 | Contamination guards | Retrieval scope stated wherever result independence matters |
| 10 | Harness separation | No hard constraint lives only in the prompt; budgets and permissions enforced outside |

## Additional checks for orchestrated runs

Answer each before launching a run that delegates to workers or gates return on review:

- Does every delegated worker have a contract with named checks, and does downstream work wait for it?
- Is every mechanically checkable part of the TASK predicate expressed as a runnable check?
- Does the brief say which audit findings block return, and route each one back as a recall with acceptance criteria and a retry cap?
- Does the agent that acts on audit findings get as much capability and prompt design as the auditor?
- Will the brief be judged across several runs, with at least one check that sits outside the model loop?

## Red-team pass

Give the brief to a fresh model instance with the question "What is the cheapest way to make this look done without solving the problem?" Patch every answer that names a concrete near miss the brief would currently accept, either by adding it to DOES NOT COUNT or by adding a check that catches it. Stop when a pass returns only near misses that are already excluded or already caught; "find more problems" has no natural end, so the stopping rule has to be explicit.
