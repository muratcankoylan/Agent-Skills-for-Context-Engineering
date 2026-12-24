# Which instruction should change after a failed run?

Start with the first observable failure. The studies below cover different models, workloads, training procedures and evaluators. Use each to choose a comparison you can run. A reported result belongs to the original setting until a matched trial shows it transfers.

| Trace evidence | First comparison | Keep fixed |
| --- | --- | --- |
| Work stopped with missing records. | Show the verified backlog after each restart. | Task manifest, access and total budget |
| A correct candidate was discarded. | Replay selection on saved candidates with an independent check. | Candidate pool and reference outcome |
| Workers repeated one approach. | Allow independent attempts before sharing findings. | Tools, worker budget and final verifier |
| A reviewer found the error but it recurred. | Send the reviser a failing case and an acceptance check. | Reviewer, original artifact and revision budget |
| Success varied across identical briefs. | Repeat the unchanged configuration before editing. | Workload, controller, tools and model version where available |

## Give-up drift and premature termination

[Diagnosing and Mitigating Context Rot in Long-horizon Search](https://arxiv.org/abs/2606.29718) reports increasing uncertainty and abandoned searches as trajectories lengthen. On a replay, identify what the agent had already established and what it still needed. Compare a shorter working context with the original, keeping source records available. If removing history also removes an unresolved dependency, a shorter run can look efficient while producing less.

[PushBench](https://arxiv.org/abs/2605.23574) tests whether an agent actually completes a requested number of distinct valid items. In settings where the ordinary controller and one requiring a completion check finished no instances, the authors report 69–78% success for a controller tracking retrieval state and 25–50% for one tracking unfinished work units. These are distinct comparisons (`claim-long-horizon-state-ledger`).

For an invoice batch, derive the backlog from the input manifest and accepted item revisions. After interruption, give the next worker the remaining IDs, prior failure categories and access limits. Count duplicate submissions, premature completion reports and unresolved items separately. A verifier that correctly refuses an incomplete batch still needs a way to indicate which items remain.

[BudgetThinker](https://arxiv.org/abs/2508.17196) combines periodic budget signals with training. Its results leave the effect of adding ordinary reminders to an existing agent unresolved (`claim-long-horizon-give-up-drift`). To test reminders, keep the enforced ceiling identical and vary only the information shown to the worker. Check completed work and overspending attempts. [METR's time-horizon study](https://arxiv.org/abs/2503.14499) estimates reliability against tasks of different human durations. Derive a run's actual deadline from its constraints.

## The verification bottleneck

[Large Language Monkeys](https://arxiv.org/abs/2407.21787) reports that generating more samples can increase the fraction of tasks with at least one correct answer while selection methods plateau. [Evaluating Test-Time Scaling of General LLM Agents](https://arxiv.org/abs/2602.18998) examines the corresponding issue across agent tasks. For each task, record whether any candidate passed an independent check and whether the chosen candidate passed. The difference identifies cases a better selector could recover (`claim-long-horizon-verification-gap`).

If no candidate passes, investigate evidence, tools or approach selection. If one passes but the chosen answer fails, keep the pool fixed while changing the verifier. Charge extra evaluation work to the comparison. Test a case with no correct candidate to see whether the selector can abstain.

[QEDBench](https://arxiv.org/abs/2602.20629) found that some proof judges awarded inflated scores relative to expert reviewers. A polished argument can conceal a missing step. Three complementary research directions suggest tests for artifact review.

- [Pseudo-formalization](https://arxiv.org/abs/2605.20531) separates premises, local claims and derivations. Try reviewing one claim at a time, then verify the dependencies between claims.
- [ProofBench and ProofGrader](https://arxiv.org/abs/2510.13888) study graded judgments with reference material. Check the rubric against known examples, keeping any violation that disqualifies the result separate from an aggregate score.
- [Prover-verifier games](https://arxiv.org/abs/2407.13692) study training for conclusions that are easier to check. For a prompt experiment, ask one worker for inspectable intermediate artifacts and test whether reviewers find seeded defects more reliably. This experiment changes instructions, while the paper changes training.

## Diversity collapse in parallel search

[An idea generation study](https://arxiv.org/abs/2604.18005) reports that dense communication can speed convergence and that authority cues can narrow the ideas explored. [A committee study](https://arxiv.org/abs/2604.03809) reports more similar reasoning on harder questions and sensitivity to the embedding model used to measure similarity. Unanimity can reflect shared evidence or shared error (`claim-long-horizon-diversity-collapse`).

Compare one sequential search, independent workers and workers assigned distinct hypotheses. [ParaThinker](https://arxiv.org/abs/2509.04475) and [outline-guided path exploration](https://arxiv.org/abs/2602.08344) motivate testing whether earlier choices constrain later exploration. Count distinct mechanisms, shared source dependencies and verified outcomes. An alternative phrasing of the same failed proposal counts once.

For selection, [Scaling Test-time Compute for LLM Agents](https://arxiv.org/abs/2506.12928) compares several ways to combine results. Test reviewing all candidates together against pairwise selection on the same saved pool. Blind authorship and vary order. Measure whether an extra revision actually helps after a failed check and how often it breaks an already correct answer.

## Orchestration and delegation

[AOrchestra](https://arxiv.org/abs/2602.03786) constructs assignments from instructions, context, tools and model. [Decentralized Multi-Agent Systems with Shared Context](https://arxiv.org/abs/2606.10662) explores sharing intermediate findings. To preserve early independence and avoid later duplication, let workers record their initial tests privately. Then share evidence, failed cases and open dependencies with authorized participants.

[An orchestration survey](https://arxiv.org/abs/2605.02801) separates decisions about spawning, assigning, communicating, combining and stopping. Inspect each separately. A good final result can conceal expensive duplicate work. A correct stop at a spending limit can leave a required deliverable unfinished.

## Handoff contracts and homogeneous loops

The [MASS analysis](mass-handoff-contracts.md) distinguishes the wording of a worker's assignment from checks at the next handoff. It includes an example of divergent outcomes under identical prompt text. Retain failure traces and repeat the unchanged brief before attributing a difference to a rewrite. If the same model proposes, judges and revises an artifact, include a check it cannot redefine.

## Frontier-model open-problem record (2026)

OpenAI's [Cycle Double Cover prompt](https://cdn.openai.com/pdf/04d1d1e4-bc75-476a-97cf-49055cd98d31/cdc_prompt.pdf) for GPT-5.6 Sol Ultra allowed up to 64 concurrent agents and gave an eight-hour effort instruction (`claim-long-horizon-cdc-run`). These are prompt settings. Actual concurrency, elapsed time and independent verification require separate evidence.

The [annotated brief](cdc-prompt-annotated.md) shows how to define near misses and separate successful completion from interruption. For any claim of a novel result, independently search for prior work, record what the proposing worker saw, identify exact human repairs and distinguish the submitted artifact from the verified one. A previously published answer can be correct while defeating a novelty claim.
