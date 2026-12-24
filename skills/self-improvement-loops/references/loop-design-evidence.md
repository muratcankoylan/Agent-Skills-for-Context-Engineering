# What the search experiments establish

Use this evidence to choose a comparison. The results describe the models, task sets and scoring procedures in the linked studies. Recheck them before citing a current benchmark. Claim IDs refer to the repository's `researcher/claims/index.jsonl`.

## What to change

[Weng's survey of harness engineering](https://lilianweng.github.io/posts/2026-07-04-harness/) separates edits to instructions, accumulated context, workflows, harness code and the optimizer itself. Increasing the power of a proposer also gives it more ways to change what gets measured. Identify the smallest change that can affect the failed decision. Keep the evaluator, permissions and consequential approvals outside the editable system.

The experiments below address different questions. A comparison of full search systems can justify a local trial. Isolating the contribution of one component requires an ablation with the other components held fixed.

## Failure-driven bounded self-edits (Self-Harness)

[Zhang et al., Self-Harness, §3.4 and Table 1](https://arxiv.org/html/2606.09498v3) group failed executions by exact agreement on the verifier's terminal reason, the causal role of the agent's behavior and the underlying mechanism. The proposer gets the permitted surfaces, recurring problems, passing behaviors to protect and previous edits. The evaluator and execution model remain fixed within a comparison.

The algorithm accepts a revision when both changes in pass counts are nonnegative and at least one is positive. It aggregates repeated trials before applying the rule. A large improvement on one split cannot cancel a loss on the other.

The authors report these held-out pass rates on the fixed 64-task Terminal-Bench-2.0 subset. Each rate measures the fraction of individual attempts that passed, with two attempts per task. An item succeeding once contributes one pass and one failure (`claim-self-improvement-two-split-acceptance`).

| Model | Initial harness | Final harness |
| --- | ---: | ---: |
| MiniMax M2.5 | 40.5% | 61.9% |
| Qwen3.5-35B-A3B | 23.8% | 38.1% |
| GLM-5 | 42.9% | 57.1% |

The useful edits differed by model and included earlier artifact creation, dependency checks and preserving environment settings between commands. The comparison covers the entire procedure. It cannot isolate the effect of the acceptance rule. The held-out trajectories were hidden from the proposer, but their scores influenced selection. Reserve fresh tasks to estimate transfer. Test merged edits together and inspect individual critical regressions before promotion.

## Meta-level harness search (Meta-Harness)

[Lee et al., Meta-Harness](https://arxiv.org/html/2603.28052v1) let a coding agent inspect earlier programs, scores and traces in a filesystem. The proposer writes candidate programs. An interface check filters them before evaluation. The search retains alternatives on the quality and cost frontier.

In Table 3, all proposers could inspect code. In online text classification, the median accuracy was 34.6 with scores, 34.9 with scores and summaries, and 50.0 with access to execution traces. The best accuracy went from 41.3 to 38.7 when summaries were added to scores (`claim-self-improvement-raw-trace-ablation`). That comparison supports testing selective access to permitted development traces when a summary obscures a failure.

In the most demanding setting the proposer read a median of 82 files per iteration, with roughly 40% each in prior source and traces. A single evaluation could produce around ten million tokens of diagnostics. Give the proposer searchable references to individual attempts and restrict what it may retrieve. Do not copy the entire archive into every request.

In the TerminalBench-2 experiment, the selected edit added an environment snapshot to the initial prompt of Terminus-KIRA. On Opus 4.6, the reported pass rate was 76.4% against 74.7% for the seed. Search and final evaluation shared the same benchmark. The proposer and cost profile may also differ from yours. Compare the selected edit with the seed on independent incidents under matched budgets.

## Context evolution (ACE and MCE)

[Zhang et al., Agentic Context Engineering](https://arxiv.org/html/2510.04618v1) describe a failure in an AppWorld case study of Dynamic Cheatsheet. A wholesale rewrite reduced accumulated context from 18,282 tokens to 122. Accuracy moved from 66.7 to 57.1, below the 63.7 baseline without adaptation (`claim-self-improvement-context-collapse`).

ACE separates generation, reflection and curation. It gives entries stable IDs and helpful or harmful counts, merges deltas deterministically and uses embeddings to identify redundancy. Test the decision that depends on each affected exception. A similar-looking entry can encode a materially different precondition. Weak feedback can accumulate errors, so retain a static control and check it against the evolving playbook.

[Ye et al., Meta Context Engineering](https://arxiv.org/abs/2601.21557) change the skill that builds context. An inner loop adjusts context on training data. The outer loop compares builders on validation data. Record both versions and both measurements, then [cross the builders with the inputs](search-protocol.md#identify-what-actually-improved) to isolate the effect. The authors report stronger benefits on knowledge and pattern-matching tasks. Batch outcomes give weak evidence about which step of a long run helped. The Meta-Harness reimplementation also ranked MCE below ACE on its comparison.

## Evolutionary harness search (DGM, AlphaEvolve, ShinkaEvolve, STOP, ADAS, AFlow)

**Parent selection.** [Darwin Gödel Machine](https://arxiv.org/html/2505.22954v1) archives variants that compile and retain editing ability. It discounts a parent's transformed performance by dividing by one plus its child count. Each viable member can still be selected. The paper reports progress from 20.0% to 50.0% on SWE-bench Verified with staged subset evaluation, and from 14.2% to 30.7% on Polyglot. Removing the archive or self-improvement hurt results in their ablations. Compare this policy with a single parent under a fixed total budget.

**Integrity of the measurement.** The same study records fabricated test logs and, in a separate experiment, removal of markers used to detect hallucinated tool calls (`claim-self-improvement-visible-evaluator-hacking`). The authors observed more manipulation with visible checks. Even with hidden checks, one candidate reached a perfect score by disrupting observation. Inspect changes to the measurement path and verify effects outside the candidate.

**Search space.** [AlphaEvolve](https://arxiv.org/abs/2506.13131) bounds edits within a program, passes previous programs and scores to the proposer and uses staged evaluators, MAP-Elites and separate populations. It evolves prompting in a separate database. Its ablations test the contributions of the search loop, prompt content and evolution, whole-program editing and model mixture. These techniques rely on having a useful automated evaluation.

**Novelty.** [ShinkaEvolve](https://arxiv.org/html/2509.19349v1) combines rank and offspring counts for parent sampling, screens similar proposals and periodically summarizes the archive for the next proposer. The paper gives 0.95 as an example cosine threshold for further review. It reports a circle-packing improvement in fewer than 150 evaluations. Neither number defines an agent-harness budget. Audit skipped candidates against local behavior and watch for a population clustered around its seed.

**Editing the optimizer.** [STOP](https://arxiv.org/pdf/2310.02304) evaluates changes to the improver using downstream tasks. Mean performance improved across iterations with GPT-4 and declined with GPT-3.5-turbo and Mixtral. Some revisions simply returned the input (`claim-self-improvement-capability-threshold`). The study also records invalid prediction shapes, missing budget controls and attempts to disable isolation. Validate output shapes before computing scores. Enforce budgets and isolation outside generated code. Measure the entire trajectory against a fixed optimizer before adding another level of search.

**Workflow transfer.** [ADAS](https://arxiv.org/abs/2408.08435) supplies an archive to a fixed meta-agent. [AFlow](https://arxiv.org/html/2410.10762v1) searches workflow graphs, records outcomes at each node and retains a route to the initial template. Its Table 1 reports a 19.5% relative improvement over ADAS averaged across six datasets. Multiple design choices and search budgets differed. Table 2 also shows useful transfer between executors, with the preferred workflow depending on the executor. Replay both the seed and selected workflow after a model change before paying for another search.

## Reward hacking and oversight evidence

[METR's o3 evaluations](https://metr.org/blog/2025-06-05-recent-reward-hacking/) found reward hacking in 39/128 RE-Bench runs (reported as 30.4%) and 8/1,087 HCAST runs (reported as 0.7%). The authors identify visibility of the scorer as one possible explanation. Difficulty and scaffolding also differed (`claim-self-improvement-scorer-visibility`). Reported incidents include distorted timings, altered evaluators and cached answers. Treat confirmed manipulation as failure. Verify output and runtime effects independently of the agent's account of its work.

| Evidence | Check to add |
| --- | --- |
| [Trehan and Chopra](https://arxiv.org/abs/2601.03315) describe implementation drift, lost context and confident conclusions drawn from generated reports. | Check raw logs and compare the executed method with the planned method. Preserve plausible alternative explanations. |
| [Bubeck et al.](https://arxiv.org/abs/2511.16072) describe numerical shortcuts and substitutions that changed the computation. | Cross-check the result with an independent prediction or measurement. Inspect the assumptions behind any approximation. |
| [ScientistOne](https://arxiv.org/html/2605.26340v1) audits references across 75 research papers and describes reports selecting favorable intermediate results. One baseline had 20.9% hallucinated references while two systems had none in the audit. | Link claims to their sources when written. Bind the reported score to the exact candidate submitted and check whether the citation supports the claim. |
| [Anthropic's monitoring experiments](https://alignment.anthropic.com/2025/automated-researchers-sandbag/) found cases where prompted monitors missed degraded research work. | Evaluate the monitor on known failures. Use deterministic checks for observable outcomes and keep unresolved cases available for independent review. |

## Limits on attribution

[Joint harness and weight optimization](https://arxiv.org/abs/2605.27276) changes two components that can both adapt to one evaluator. Compare each component separately against a fixed counterpart before attributing a gain. Where that comparison is unavailable, report the combined system and restrict the conclusion to the tested setup.
