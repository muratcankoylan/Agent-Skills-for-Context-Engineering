# What survived the shorter skill format?

This report records the development draft between the third and fourth previews. The fourth preview rewrites the instructions further. Its [separate recovery exercise](../recovery/README.md) uses the later files.

We checked whether an agent can still identify the right action, recover the evidence needed to take it and use the installed examples without guessing at the interface. We found two different problems. The shorter procedures sometimes dropped a decision rule. In other places the rule survived but the example could not produce the promised result.

The starting points were [version 2.0](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering/tree/v2.0.0/skills), [version 2.3](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering/tree/v2.3.0/skills), [the 20 skills immediately before the rewrite](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering/tree/9f062cad10b9d2d46c0aa4206b025be6bb5a85b1/skills) and [the published preview](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering/tree/ed5135f8a2d990a6ff236fc6f258bf390fb418a8/skills). We also inspected the two local drafts for earlier examples. The first two releases supply historical material. Only the last two public snapshots entered the decision comparison below.

## Evidence from actual handoffs

A fresh worker tried to implement the documented writer handoff using the preview. The supervisor example used `attempt: w3`. The helper accepts integer attempts. It ignored that value. The worker completed the integration by borrowing the attempt, sender and retry limit from other examples. A second worker using the revision could pass the documented fields directly. Both implementations handled a timeout, ignored the delayed reply and accepted the retry. The remaining assumption is that the host authenticates the sender. A YAML field cannot do that.

A second discrepancy needed no model. The project pipeline extracted confidence from a sentence in the demo summary, clipped a rating of 97 to 10 and treated a negative rating as positive. Its revised parser reads the two fields only from the score section. It reports malformed rows and leaves their scores unset. A caller still needs to compare returned IDs with the input manifest to catch absent rows.

Recheck the documentation against the helpers from the repository root.

```sh
python3 -m unittest researcher.scripts.tests.test_skill_examples researcher.scripts.tests.test_pipeline_template
python3 researcher/scripts/package_skills.py
```

The tests consume the published data blocks. They check the coordinator, a missing policy exception, changed dependencies and a degradation experiment with a missing replay. They never execute code extracted from Markdown. During the review we also ran seven inspected Python examples in isolated copies, including the RDF queries with RDFLib. That manual check must be repeated when those snippets change.

## Decision cases

One fresh Codex worker per condition received the same [24 questions](tasks.json) as one batch. The [key](key.json) was set before collecting answers. Each question asks for a flat list of decisions. Regrade the original captures with `python3 researcher/benchmarks/effectiveness/retention/grade.py`. A case passes only if every answer matches in order, type and value. A missing case fails. The script rejects duplicate and unexpected keys.

| Material available | Cases matching the key | Disagreement |
| --- | ---: | --- |
| [No skills](none.json) | 24/24 | None |
| [Before the rewrite](earlier.json) | 23/24 | Advanced evaluation |
| [Published preview](preview.json) | 24/24 | None |
| [Intermediate draft](revised.json) | 24/24 | None |

The earlier worker followed a prior instruction to turn inconsistent judgments into a tie. When one order gives a winner and the other a tie, the review key requires human review. The instructions explicitly distinguish these outcomes now. Four skills were absent before the rewrite. The earlier worker answered those questions unaided.

**No accuracy advantage was demonstrated.** The control solved every case. These questions name the skill, supply the decisive facts and often constrain the answer choices. They cannot show whether a host discovers a skill, whether a worker finds the right evidence in a long run or whether a revision preserves quality on an unfamiliar workload. The test author also edited skills. The cases are public development examples. Individual decisions inside a case and cases answered by one worker are dependent.

The three skill conditions used frozen copies of the entrypoints, Markdown references and Python helpers. Each file was explicitly allowed for the candidate snapshot. The task packet and grading key were outside those files. Workers were instructed to consult the matching skill when present, use only their assigned folder, avoid network access and write one answer file. Access boundaries were instructional. Workers reported which files they used. We have no independent read telemetry, fixed model build, repeated trials or cost trace. The handoff exercises used separate workers and scripts outside the frozen skill directories.

| Snapshot | Tree digest from the freeze receipt |
| --- | --- |
| Before rewrite | `sha256:b418d95c911d42aad2ef8bd8c7675b8bf814977e4c9b08e63f1108665990a8c7` |
| Preview | `sha256:8f0ca64b13794b1db1332c63df19f522d69aa167182ce74b637427be77598ab2` |
| Intermediate draft tested | `sha256:bd9bbf2035710d4e920f775e4de0cddbdb41182280f4556a4b929bd397e0d3ec` |

After the trials, we added the observation about the fully successful control to the evaluation metrics reference. That is the only skill file that differs between the tested revision and the post-trial snapshot (`sha256:2404a25557f0a5f8d9c4637238b860a4fe0edb36f483811e98fbd3251b995c57`).

For a stronger comparison, give workers unseen traces without skill names, vary access and interruption timing, and observe the effects at a disposable destination. Randomize conditions within task families. Match model, tools, total budget and starting state. Record actual reads, instructions loaded, invalid actions, unresolved outcomes and rework. Include one unaffected case per repair and a task where no skill is appropriate. Measure the cost of loading the extra detail.

## What to preserve in the next edit

The 20 existing skill names and the preview's four additions retain their descriptions. Each entrypoint carries the first decision and points to the relevant example or protocol. The table lists the checks to repeat when editing that material. It also identifies limits that a longer instruction cannot remove.

| Skill and worked material | Decision that must survive |
| --- | --- |
| [Context fundamentals](../../../../skills/context-fundamentals/references/context-components.md) | Rebuild the request a worker actually saw. An exception split from its clause can invalidate a short answer. |
| [Context degradation](../../../../skills/context-degradation/references/patterns.md) | Test a remedy on the affected request and an unaffected historical lookup. Keep missing measurements visible. |
| [Compression](../../../../skills/context-compression/references/evaluation-framework.md) | Replay a repeated delta and a late correction. An older passing test cannot approve a later revision. |
| [Optimization](../../../../skills/context-optimization/references/optimization_techniques.md) | Recalculate prefill after an early edit. A smaller input can cost more on a warm cache. |
| [Filesystem context](../../../../skills/filesystem-context/references/implementation-patterns.md) | Verify the successor can recover the exact version before replacing a result with a pointer. |
| [Memory systems](../../../../skills/memory-systems/references/implementation.md) | Resolve every relationship at the requested effective time and knowledge cutoff. |
| [Compaction control](../../../../skills/compaction-control-profiling/SKILL.md) | Check the trigger order at each budget and distinguish fallback success from model control. |
| [Self-managed context](../../../../skills/self-managed-context/references/harness-protocol.md) | Exercise stale bases, lost receipts, role preservation and access changes before enabling live edits. |
| [Tool design](../../../../skills/tool-design/references/best_practices.md) | Resolve the actual server, keep follow-up fields and verify each effect of a partially successful operation. |
| [Multi-agent patterns](../../../../skills/multi-agent-patterns/references/frameworks.md) | Match task, revision, trusted sender and integer attempt. A late success cannot consume a new attempt. |
| [Hosted agents](../../../../skills/hosted-agents/references/infrastructure-patterns.md) | Separate lease ownership, readiness, private restore and child shutdown. |
| [Latent briefing](../../../../skills/latent-briefing/references/attention-matching-formulation.md) | Verify cache round trips, correction support and the fallback when no position survives. A local calculation cannot certify a serving kernel. |
| [Beliefs and intentions](../../../../skills/bdi-mental-states/references/sparql-competency.md) | Check plan feasibility separately from an open route. Test missing evidence, branching and cycles. |
| [Long-horizon prompting](../../../../skills/long-horizon-prompting/references/task-brief-template.md) | Require the reviewer to examine the builder's exact output. A blocking defect invalidates dependent measurements. |
| [Project development](../../../../skills/project-development/references/pipeline-patterns.md) | Reconcile the full batch and repeat only the earliest invalid stage. |
| [Harness engineering](../../../../skills/harness-engineering/references/trial-history.md) | Recover between scoring and decision without recording the result twice or publishing against a changed base. |
| [Self-improvement](../../../../skills/self-improvement-loops/references/search-protocol.md) | Separate an improved input from an improved builder. Preserve useful exceptions and rejected attempts. |
| [Instruction review](../../../../skills/instruction-surface-security/references/runtime-review.md) | Verify the effective inputs in parent, child and resumed sessions. Correct arithmetic can coexist with a scope mismatch. |
| [Evaluation](../../../../skills/evaluation/references/metrics.md) | Distinguish first-try success, occasional success and consistent success. Inspect critical failures separately. |
| [Judge calibration](../../../../skills/advanced-evaluation/references/metrics-guide.md) | Measure bad approvals against the correct population and retain referrals. |
| [Evidence reconciliation](../../../../skills/evidence-reconciliation/references/conflicts.md) | Reconcile attempts and distinct items before comparing totals. |
| [Retrieval diagnostics](../../../../skills/retrieval-diagnostics/references/trace-format.md) | Identify the loss at a merge without manufacturing an observation for an unlogged step. |
| [Mid-run steering](../../../../skills/mid-run-steering/references/steering.md) | Preserve a second correction when an earlier acknowledgement arrives. |
| [Runtime continuity](../../../../skills/runtime-continuity/references/restart-drills.md) | Recover a batch per operation. An absent receipt cannot establish that nothing happened. |

We deliberately left out old fixed success thresholds, simulated model scores, automatic ties for inconsistent votes, provider-specific snippets without a tested runtime and assumptions that an instruction can enforce a permission. Use the historical versions for provenance. Reintroduce a technique when a concrete task requires it and a check can distinguish a correct implementation from a plausible failure.
