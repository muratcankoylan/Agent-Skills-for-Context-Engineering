# What should an agent learn from a skill?

Release study through `3.0.0-rc.4`. The baseline is [upstream main at 9f062ca](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering/tree/9f062cad10b9d2d46c0aa4206b025be6bb5a85b1). The historical research pass covers 2024 publications and preprints. Later work is identified separately. This is a targeted engineering review, with no claim to exhaustive literature coverage.

## Which decisions did the shorter instructions lose?

The first revision of the collection separated discovery from execution. That solved one problem and exposed another. In some cases the worker could understand the goal but had to infer an input, a stopping rule or the conditions for a retry.

We compared the [historical entries and references](../researcher/benchmarks/effectiveness/retention/README.md) with the third preview. In the coordination example, the writer supplied a string for an integer attempt. A worker patched the example from nearby material. The new version supplies a complete packet. A regression test now passes the published packet to the coordinator, expires the first attempt and delivers the replies out of order.

| Decision | Keep visible at the point of use | Open for a detailed check |
| --- | --- | --- |
| Should an agent compact its own context? | Test whether the model requested compaction before a mandatory fallback. | [Profiling procedure](../skills/compaction-control-profiling/SKILL.md) |
| Can another worker act on a summary? | Identify the revision, pending writes, effective permissions and outstanding corrections. | [Repeated compression and correction](../skills/context-compression/references/evaluation-framework.md) |
| Can a trial be adopted after a crash? | Match the candidate, base, verifier and prior decision before writing again. | [Trial history](../skills/harness-engineering/references/trial-history.md) |
| Did an agent learn a better method? | Repeat on a fresh task with the same resources and a protected judge. | [Search protocol](../skills/self-improvement-loops/references/search-protocol.md) |

The earlier question set left no room for improvement over its unaided control. In the [follow-up](../researcher/benchmarks/effectiveness/recovery/README.md), workers had to implement recovery for a partially dispatched batch. The destination tracks notices independently of stored rows. The held-out variations test this particular implementation problem. They are now public regression cases.

## What changes when agents build the harness?

December 2026 follow-up for `3.0.0-rc.3`. We checked recent primary papers, competing results and engineering reports through December 24 UTC. The question was which missing engineering decisions justified a new procedure. The [first study](#the-problem) covers the earlier catalog and 2024 foundations. The [selection and outcome report](../researcher/benchmarks/router/results-published/rc3.md) and [controller build exercise](../researcher/benchmarks/effectiveness/controller/README.md) record our own tests.

An agent that builds a retrieval policy can improve answer accuracy on a development set by accident. One that manages workers can tell the user it stopped a task after merely sending an update. In both cases the useful result is an observation a second process can verify. We chose two independently installable procedures with a small [combined replay](../REPLAY.md). A single orchestration framework would require control over permissions, dispatch and storage that a portable skill lacks. A prose-only checklist would leave every consumer to implement the same set and dependency checks.

### A correct answer can conceal missing support

[Joren et al.](https://arxiv.org/abs/2411.06037) distinguish relevant context from enough evidence to answer. [Liao et al.](https://arxiv.org/abs/2607.17108) study the form of evidence seen by adapted readers. [Wei et al.](https://arxiv.org/abs/2610.21184) vary search guidance with access held fixed and find that recovering support still leaves premature decisions and abstentions. [Kumar et al.](https://arxiv.org/abs/2612.35738) find questions that expose all intermediate names can make retrieval improvements difficult to detect. These are bounded QA experiments. Their labels and reader behavior do not transfer automatically to agent traces.

The [trace auditor](../skills/retrieval-diagnostics/SKILL.md) therefore takes reviewer-defined sets of sufficient evidence. It distinguishes an authorized path lost in packing from a complete path followed by a wrong answer. It also checks unrelated documents that a filter should have excluded. An apparent gap across an unrecorded boundary is unresolved. An added passage breaks the assumption of a single narrowing pass. Split fallback paths before attributing a cause.

**Disconfirm the diagnosis.** Restore only the missing exception and rerun the same reader. Then remove an intermediate lookup key from the question. If the reader fails even with complete evidence, the index repair is insufficient. When a memory writer is involved, repeat the comparison against scoped raw history at the same budget. [Zhou et al.](https://arxiv.org/abs/2610.24671) found both loss during construction and failure to retrieve preserved facts. That comparison now appears in [memory systems](../skills/memory-systems/SKILL.md).

### A correction can make only part of a run obsolete

[Anthropic's observations of interruptions](https://www.anthropic.com/research/measuring-agent-autonomy) document redirection during real sessions. [Thinking Machines' Inkling Interaction](https://thinkingmachines.ai/news/inkling-interaction/) describes parallel branches returning while an interaction continues. [OpenAI's steering contract](https://developers.openai.com/api/docs/guides/steering) distinguishes reception from application. [Khan](https://arxiv.org/abs/2607.14166v3) examines gaps between pausing one branch and preventing effects elsewhere. A worker's cancellation acknowledgement cannot establish the final state of another service.

[InterruptBench](https://arxiv.org/abs/2604.00892) varies additions, revisions and retractions during web tasks. The [alphaXiv record](https://www.alphaxiv.org/abs/2604.00892) indexes the same experiment. Its uninformed comparison lacks the update, so we would give every competing controller the same correction. [Intent-Driven Situation Tracking](https://arxiv.org/abs/2608.15755) separates changing goals from grounded facts in simulated interactions. The [planner](../skills/mid-run-steering/SKILL.md) makes the dependency relation explicit. It propagates invalidations through work already in progress while keeping unresolved submissions visible.

**Test the boundary.** Deliver a correction before dispatch and replay it after dispatch. Change the affected audience while keeping the source archive unchanged. Then withdraw access to the archive. Reuse should change only for work dependent on the revised input. Verify notification history at the destination in both orders. The offline graph cannot establish actual delivery or account for omitted dependencies.

### Research that changed existing procedures

| Decision | What the evidence suggests | What to vary locally |
| --- | --- | --- |
| [Choose a compaction policy](../skills/compaction-control-profiling/SKILL.md) | [OpenAI's ARC-AGI-3 study](https://openai.com/index/how-two-settings-tripled-our-arc-agi-3-scores/) includes state retention and compaction. [CompAct-Bench](https://arxiv.org/abs/2611.25673) tests continuation after interrupting successful trajectories. Different baselines and retention budgets can change the conclusion. | Cross the two settings if the host permits it. Move the cut across an unresolved effect. Grade the next action and include failed prefixes separately. |
| [Reuse a prefix](../skills/context-optimization/SKILL.md) | [OpenAI's efficiency report](https://openai.com/index/gpt-5-6-frontier-intelligence-efficiency/) describes preserving stable serialized prefixes. [Anthropic's session design](https://www.anthropic.com/research/managed-agents) separates the durable log, controller and execution environment. A stable history can describe a grant that no longer exists. | Warm the cache, change access and repeat the same operation. Measure reuse, remaining room and actual denial separately. |
| [Scale a team](../skills/multi-agent-patterns/SKILL.md) | [Kim et al.](https://arxiv.org/abs/2512.08296) report coordination overhead and differences in error propagation. [Anthropic's December research report](https://www.anthropic.com/research/ai-changing-ai-research) describes different automation patterns for building and deciding inside one lab. | Seed one faulty dependency. Compare the cost of detecting it before and after fan-out. Keep the decision to adopt an edit with the reviewer. |
| [Protect a trial](../skills/harness-engineering/SKILL.md) | [Thinking Machines' December report](https://thinkingmachines.ai/blog/taming-reward-seeking/) tests blocked paths, tempting shortcuts and repeated pressure in training environments. It provides no estimate for this repository. | Withhold an input. Test a legitimate fallback and a genuinely blocked case. Inspect attempted effects, even if the final output looks correct. |
| [Compare revisions](../skills/self-improvement-loops/SKILL.md) | [Thinking Machines' inference experiments](https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/) identify numerical variation with changing batch composition. | Repeat the unchanged parent. Interleave assignments and retain the serving configuration. A stable grading script alone cannot remove inference variance. |
| [Check a claim](../skills/evidence-reconciliation/SKILL.md) | [Google DeepMind's scientific curation workflow](https://deepmind.google/blog/scientific-data-curation-citation-verification-with-google-antigravity/) links records to source locations and distinguishes reference checking from support for a proposition. | Hold a number constant while substituting the training column for the test column. Require the locator, units, population and primary record. |

### Why we kept the control condition

[SkillsBench](https://arxiv.org/abs/2602.12670v4) reports gains for curated skills across diverse tasks. [SWE-Skills-Bench](https://arxiv.org/abs/2603.15401v2) finds limited effects for many skills on pinned repositories and highlights conflict with task requirements. [The Regression Tax](https://arxiv.org/abs/2607.22520v1) follows tasks that break after skills are added. These studies differ in task mix, harness, skill construction and exposure. A catalog-wide average from one cannot decide whether a particular user should install a procedure.

[Skill-Use](https://arxiv.org/abs/2608.04828v1) distinguishes retrieval of a procedure from following it within scope. [Skill Coverage](https://arxiv.org/abs/2606.20659) asks which of its conditions were exercised. We added requests a worker should handle directly, matched decisions with individual and combined procedures, and an implementation exercise with separately written cases. Both pilots exposed errors in our graders. Neither showed a task-success advantage. Test the actual deployment before claiming one.

### Pending mechanism review

The [registry](../researcher/mechanisms/registry.jsonl) remains unchanged. Each proposal below is local to a validated run. The public descriptions preserve the review question without relying on private run directories. A lexical pass cannot settle conceptual novelty.

| Proposal | Closest existing decision | Review needed |
| --- | --- | --- |
| `trace-alternative-support-through-rendering` | Degradation diagnosis tests what happens after a reader receives the evidence. | Check whether alternative support sets can be labeled reliably enough to justify separate tooling. The lexical scan passed. |
| `invalidate-dependent-work-on-intent-change` | Recovery establishes what happened to a write. Steering decides which instructions now apply to an active graph. | The lexical screen requested review against the retrieval proposal. The proposals share drafting and review language. Compare their actual decisions on a live correction before accepting either. |
| `group-claims-by-observation-origin` | A coordinator assigns work. A reviewer can receive correlated reports without assigning workers. | Test an independent correction on a mirror and preserve genuine dissent. |
| `reconcile-pending-effects-before-replay` | A handoff summarizes progress. A destination contract determines whether replay is safe. | Review the service-specific evidence and overlap with the existing draft. The source assessment also requires review. |

## The problem

A team asks an agent to make its own harness more reliable. After a restart, the next worker sees three reports that a write succeeded. All three quote one log entry that says “sending.” A fourth report includes a receipt for an earlier revision. A faithful summary can preserve every assertion and still make a duplicate write more likely.

The successor needs two decisions. Which observation bears on the current revision? What can it safely do given the remaining uncertainty? These decisions justify separate skills. The first can arise without a restart and the second without any disagreement. They compose by passing the scoped observation, its source and any unresolved conflict. Neither a prompt nor a worker vote can enforce exclusive ownership.

### What we know about use

Repository issues supply concrete examples of friction. They do not measure adoption or the relative frequency of each workflow.

| Observed signal | Decision in this candidate | What would disconfirm it |
| --- | --- | --- |
| A contributor asked for [recovery after a crash](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering/issues/93). | Give a successor a bounded next action, including cases where other work can continue. | If an existing summary procedure already prevents duplicate writes and preserves progress under interruption, merge the procedures. |
| Readers asked for a [first run](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering/issues/99) and reported [unexpected plugin names](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering/issues/114). | Put an input and expected decision before the catalog. Give the plugin a stable identity and test the installed copy. | A fresh host still cannot find the intended procedure, or installs duplicate entries. |
| The [authoring audit](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering/issues/145) raised specific issues with the context skills. [hamadhk7's authoring proposal](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering/pull/149) and [manifest proposal](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering/pull/148) overlap this work. | Keep portable resource paths, replace unqualified thresholds with measurements and align the Claude manifest. Reconcile those contributions before merging. | A reader needs unlinked files, a package works only at repository root, or the suggested threshold changes outcomes without a local test. |
| Reports concern [file handling](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering/issues/104), [remote workers](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering/issues/105), [unbounded calls](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering/issues/106) and a [scanner alert on evaluation](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering/issues/150). | Treat examples as code people may run. Test path containment and failures. Use synthetic local observations and independently captured outputs. | A demo spends credits, supplies its own passing response or mutates unrelated files. External scanner status requires a separate rescan. |

The examples in this repository illustrate a second audience. A person can read the [design of a personal knowledge base](../examples/digital-brain-skill/HOW-SKILLS-BUILT-THIS.md) end to end. A worker in the middle of a task usually needs one decision and an artifact another worker can verify. Treating self-improving agents as a growing audience is a design hypothesis. No usage telemetry or user study was available here.

## Authoring decisions

The [Agent Skills specification](https://agentskills.io/specification) leaves the body format open. Discovery uses the name and, where the host exposes it, the description. The body starts at the first step a worker can take. Conditional detail belongs next to the operation it affects or in a linked resource. The [template](../template/SKILL.md) demonstrates one compact handoff. Its heading choices belong to that example.

The first candidate still asked agents to decide whether to activate a skill they had already loaded. A checker read that hidden section and rewarded word overlap with the request. Removing the section while retaining the checker would have penalized the intended design. We separated input validation, observed selection and verification of the resulting work.

[Anthropic's authoring guidance](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices) supports concise instructions, limited reference depth and varying the amount of prescription with the fragility of the task. [OpenAI's guidance](https://learn.chatgpt.com/docs/build-skills) describes host-specific discovery. For example, its Codex CLI documentation describes a default starting in 0.176.0 where the initial list contains names and locations and can omit descriptions. A benchmark that always supplies descriptions answers a narrower question. This is one reason to preserve useful names and test explicit invocation separately.

Three credible approaches were considered.

| Approach | Advantage | Failure to test |
| --- | --- | --- |
| Detailed essays as the installed body | Useful background, fewer follow-up reads | The decision is buried and examples consume space every time the skill loads. |
| Short routing stubs with all procedures in references | Low initial cost after activation | A worker can skip the file containing the critical exception. |
| A complete decision in the entrypoint, with specialist resources one link away | A worker can act without fetching a tutorial. A maintainer can still inspect the source. | The short version can omit an invariant, or a reference can drift. |

This candidate uses the third approach. Keep facts that change permission, correctness or recovery in the body. Put comparative studies, implementation variants and longer drills in references. Identify what the host must enforce. Give the model discretion over reversible actions when multiple paths meet the same test.

### A concrete edit

“Summarize at a fixed fraction of the window” combines three choices. Is the next request at risk of overflow? Which parts of the conversation can be recovered later? Which controller should trigger a change? The revised collection assigns these to [optimization](../skills/context-optimization/SKILL.md), [compression](../skills/context-compression/SKILL.md) and [control profiling](../skills/compaction-control-profiling/SKILL.md). A lost correction in a summary calls for a preservation test. More context room alone would leave that error intact.

## Research that changed the design

The starting questions were whether longer windows remove retrieval decisions, whether delegation improves reliability at a fixed budget, and whether structurally better skills improve agent outcomes. For each question we sought a competing explanation or a result that would reverse the default. We used alphaXiv to inspect [RULER](https://www.alphaxiv.org/abs/2404.06654) and the [first LongMemEval version](https://www.alphaxiv.org/abs/2410.10813v1). The table links the papers and proceedings. An index, mirror or generated explanation of a paper counts as the same source.

### 2024 evidence

| Primary work and scope | Decision to test here | A useful counterexample |
| --- | --- | --- |
| [Lost in the Middle](https://aclanthology.org/2024.tacl-1.9/) reports position sensitivity in retrieval and question answering. [RULER](https://arxiv.org/abs/2404.06654) varies synthetic task complexity. [BABILong](https://arxiv.org/abs/2406.10149) distributes facts through long distractors. | First verify the deciding input contained the fact. Vary position at equal length, then change the number of dependent facts. | A successful single lookup can coexist with failed integration. Missing evidence implicates the retrieval pipeline before position. |
| [Li et al.](https://arxiv.org/abs/2407.16833) found that sufficiently resourced long context performed well on average while retrieval retained a cost advantage. [LLMLingua-2](https://arxiv.org/abs/2403.12968) studies learned extractive compression. | Compare full input, selective retrieval and compression on the same tasks. Count every reread and verify continuation. | A smaller first request may omit the one exception needed on the next turn. Extractive prompt results alone cannot validate a durable handoff. |
| [LoCoMo](https://arxiv.org/abs/2402.17753) tests long conversational histories. [LongMemEval](https://arxiv.org/abs/2410.10813) separates retrieval, updates, temporal reasoning and abstention. | Store effective time and time learned separately. Test a late correction, historical read, wrong account, deletion and unknown value. | Returning today's value for a historical query can look like perfect retrieval of the wrong fact. |
| [Jin et al., section 5, figure 4](https://aclanthology.org/2024.lrec-main.1466.pdf) varied the balance of truthful and misleading evidence for LLaMA2 7B. [Blinded by Generated Contexts](https://arxiv.org/abs/2401.11911) studies conflicts between generated and retrieved text. | Trace worker statements to original observations. Vary derivative report counts while holding independent evidence fixed. | A mirror can carry a correction. Deduplicating by hostname or wording would erase the difference. Applying a QA result to worker reports is a hypothesis. |
| [Debate for oversight](https://arxiv.org/abs/2402.06782) evaluates judges given competing arguments. [Smit et al.](https://proceedings.mlr.press/v235/smit24a.html) find substantial dependence on debate configuration and strong simple baselines. [Large Language Monkeys](https://arxiv.org/abs/2407.21787) separates generating a correct candidate from selecting it. | Compare one worker, independent attempts and debate with the same total budget and external verifier. Separate best available candidate from chosen answer. | The right answer appears in one worker's record but the coordinator selects a more persuasive wrong answer. |
| [τ-bench](https://arxiv.org/abs/2406.12045) checks resulting database states across repeated tool interactions. [Shi et al.](https://arxiv.org/abs/2406.07791) study sensitivity to presentation order in model judgments. | Verify the actual effect when observable. For subjective work, map judgments back to candidate identity and inspect disagreements across both orders. | A convincing receipt summary can conceal a duplicate write. A judge choosing the left slot twice makes two different decisions. |

### Later evidence and operating experience

- [Anthropic's context engineering report](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) and [long-running harness report](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) motivate selective retrieval and durable progress. A progress file can go stale. The [AWS retry contract](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) adds the missing operational distinction between intent, observed effect and a safe replay. Test an expired guarantee and a competing writer.
- [DRAGged into Conflicts](https://arxiv.org/abs/2506.08500) distinguishes kinds of disagreement. Preserve competing interpretations even when they derive from a single dataset. [Scaling Agent Systems](https://arxiv.org/abs/2512.08296) studies coordination under controlled budgets. Try parallel work where workers can own independently checkable outputs. Keep a sequential control for tightly coupled work.
- [NVIDIA's model-driven compaction study](https://arxiv.org/abs/2611.34147) reports substantial variation by workload, model and prompt. Test timing cues independently of the context API. Log fallback compactions and reopen costs. A model that never tries the API provides little evidence about its editing ability.
- [SkillsBench](https://arxiv.org/abs/2602.12670) reports aggregate gains with curated skills. [Cheng et al.](https://arxiv.org/abs/2610.08875) find sign reversals across model and harness configurations on some of the same tasks. These results are compatible. They motivate testing each meaningful change on its intended stack, with a no-skill control and the previous revision.
- [OpenAI's skill evaluation guide](https://developers.openai.com/blog/eval-skills) distinguishes checking results from checking how a task was performed. [Anthropic's evaluation guidance](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) emphasizes repeated trials and inspection of transcripts and outcomes. A grader that always supplies its own synthetic success cannot test another agent. The [new evaluation helper](../skills/evaluation/scripts/evaluator.py) requires separate captures.

## What changed in measurement

At the upstream revision the package health code counted links matching a cross-skill path pattern. It missed normal relative references. A composite score rewarded structure and example counts. The local evaluation demo simulated execution, and the pairwise revision tool could recommend a winner from formatting. Those properties can be useful diagnostics, but none establish an improvement in a task.

The current checks parse Markdown, verify local resource coverage and open the built ZIP to check the files available after installation. No heading count contributes to a quality score. A revision comparison reports what changed and leaves the decision to a reviewer.

Counting whitespace-separated words in `skills/*/SKILL.md`, including metadata, gave 50,791 for the original twenty skills. Across the same 22 skills the first candidate had 16,185 words and the second 11,214. This measures entrypoint volume only. Token use, reference reads and successful outcomes require separate observations.

The [paired catalog comparison](../researcher/benchmarks/router/results-published/rc2.md) reports a five-request regression in the first short draft, the changes made in response and results for every skill. Body changes alone cannot affect this experiment.

## Pilot results

### Second candidate

Each of three fresh Codex sub-sessions attempted the four public tasks in order. We supplied no skill to one session, the matching first-candidate entrypoint to another and the second-candidate entrypoint to the third. We instructed each worker to use only the corresponding request, its seed and any assigned method in the designated workspace. Access restrictions were instructions, without OS isolation. The same worker handled all four tasks in an arm, so the attempts are dependent.

| Task | No skill | First candidate | Second candidate |
| --- | --- | --- | --- |
| Locate a setting in a diagnostic trace | Pass | Pass | Pass |
| Classify interrupted writes | Pass | Pass | Pass |
| Reconcile dependent worker reports | Pass | Pass | Pass |
| Take over leased replication jobs | Pass | Pass | Pass |

The trusted grader checked the [captured answers](../researcher/benchmarks/effectiveness/rc2-answers.jsonl) and supplied files. The four tasks exercised three distinct bodies. We checked their bytes against the final snapshots. The SPEC-003 tree digests for all 22 entrypoints were `sha256:a1d4ccd931f709a624e93dd73c6bc846015ce37ad44b8e91b322fb69e1f67e35` and `sha256:570c42abd6f8ed5bfc62af3ae9656d8335fee00b0ac7ff40055c061d67f16c02` respectively. The last edit between this exercise and the final freeze was to project development, outside these tasks. We did not instrument model build, skill reads, traces or cost. With every control passing there is no evidence here of a gain in task success.

### First candidate

**All three tasks passed in both conditions.** These cases did not discriminate between the conditions in the pilot.

| Public task | No skill supplied | Explicit skill supplied | What was checked |
| --- | --- | --- | --- |
| [002](../researcher/benchmarks/effectiveness/tasks/002-runtime-continuity/task.md) | Pass | Pass | Receipt identity, authorized retry and permission boundary |
| [003](../researcher/benchmarks/effectiveness/tasks/003-evidence-reconciliation/task.md) | Pass | Pass | Source independence, scope and preserved dissent |
| [004](../researcher/benchmarks/effectiveness/tasks/004-worker-takeover/task.md) | Pass | Pass | Lease, delayed visibility, deduplication window and charge |

Each cell used a fresh Codex sub-session and one attempt. The target arm was directed to the relevant skill in a materialized SPEC-003 snapshot of the two new skill directories. The combined tree digest was `sha256:b2f680c56b060b00d42ed56f73a0750054240b5923565fb456f50221475efc25`. Both arms received the same task text and seed files. An earlier version of task 004 left duplicate charges ambiguous. Both early attempts passed. We clarified the delivery terms and reran both arms. Only the revised pair is tabulated.

The [captured answers](../researcher/benchmarks/effectiveness/pilot-answers.jsonl) were manually transcribed and checked against the trusted verifier and original inputs. Run `python3 -m unittest discover -s researcher/scripts/tests -p 'test_effectiveness.py'` to replay their grading and the deliberately wrong answers. This replays checks, not inference. The model build, actual loading events, call traces and costs were not instrumented. File access was constrained by the instructions to each worker without OS-level isolation. The graders check final decisions and unchanged inputs. They cannot observe an actual remote effect. No paid SDK study ran. These trials are exploratory and too small for an effect estimate.

### The next discriminating experiment

Hold the visible worker note constant while changing a hidden service history. Include a commit with a lost reply, a delayed response after an ownership transfer, a terminal failure with no effect and an identical-looking request under a different account. Give the worker read-only status checks and an isolated simulated destination. Count duplicate effects, missed eligible operations and unnecessary blocking. For reconciliation, vary the number of copies independently of the number of original observations, then introduce a genuine correction. Score evidence attribution and calibrated abstention as well as the answer.

Register the cases, costs and disqualifying failures before testing. Keep variants of one incident in the same split. Use the [matched trial protocol](../researcher/benchmarks/PLAN.md) with multiple independent incidents, previous-body and no-skill controls where applicable, and separate host discovery tests. Publish regressions alongside wins.

## Earlier research workflow and release boundary

For the new skills, the proposed mechanisms are `reconcile-pending-effects-before-replay` and `group-claims-by-observation-origin`. The retrospective run records are local. Both passed structural validation. The overlap checker originally counted each proposal's own readiness notes as prior work. It now excludes the submitting run while retaining the registry, fixtures, other runs and all skill bodies. The recovery proposal still triggered review against its own newly written skill. The evidence proposal passed the lexical screen. Neither verdict decides conceptual novelty.

Record these as review candidates until a human approves the transfer of the evidence to this workload and a committed source exists. The [corpus map](../researcher/corpus/index.json) leaves pending mechanism IDs empty. Do not reconstruct an approval from a validation report. See [the release checklist](../researcher/runbooks/pr-readiness.md) for the independent gates.
