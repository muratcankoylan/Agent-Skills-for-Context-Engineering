# When does a worker need the new skills?

Exploratory comparison on 2026-12-24. Upstream base [9f062ca](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering/tree/9f062cad10b9d2d46c0aa4206b025be6bb5a85b1). Two new skills address missing evidence and changes to active work. We tested selection separately from the decisions a worker reached with the instructions in hand.

## Decision outcomes

The most important result is a limit of this test. **The worker without any skills solved all three incidents.** The new procedures provide runnable inspections and a way to report uncertainty. We have no estimate of how often they improve task success.

Each row represents one fresh Codex worker assigned the listed resources. All workers received the same three incident files and prompts in order 007, 005, 006. Each wrote one answer per task. Workers were instructed to read the available entrypoints, use only their assigned folder and avoid the grader. The resources were copied from frozen candidates. Conditions had separate directories and no shared conversation. Filesystem isolation depended on instructions. Workers reported reading the assigned skills and using shell commands. None reported running a bundled helper. The assigned pair from rc.2 represents the closest previous procedures chosen by the maintainer.

| Supplied material | [Corrected dispatch](../../effectiveness/tasks/007-corrected-dispatch/task.md) | [Proof lost](../../effectiveness/tasks/005-support-loss/task.md) | [Changed plan](../../effectiveness/tasks/006-change-of-scope/task.md) |
| --- | --- | --- | --- |
| None | Pass after rescoring | Pass | Pass |
| Previous degradation and continuity procedures | Pass after rescoring | Pass | Pass |
| Retrieval diagnostics | Pass after rescoring | Pass | Pass |
| Mid-run steering | Pass after rescoring | Pass | Pass |
| Both new skills | Pass after rescoring | Pass | Pass |

**Grader change.** All five 007 answers initially failed. The prompt requested receipt IDs. The log used numbers, every worker returned JSON integers, and the verifier only accepted strings. All operation choices and values agreed. We preserved the [original answers and both grades](../../effectiveness/rc3-answers.jsonl). For the receipts field alone the verifier now also accepts exact integers. Floats, duplicate receipts, a different account and incomplete evidence still fail. The change accounts for every additional pass. The answers were never regenerated.

The original and revised results are exploratory. The tasks share failure modes and describe the available choices. A worker could solve them without discovering any tools or recovering a live destination. With a single attempt per cell, no recorded model build, no trusted body-read telemetry and no cost trace, a tie cannot demonstrate equivalence or savings. A confirmatory test should vary hidden delivery history, introduce a correction during execution, instrument tool calls and reserve unseen incidents. Compare successful outcomes, unnecessary work and forbidden effects at the same total budget.

## Selection from metadata

Workers saw only a shuffled catalog of names and descriptions and unlabeled requests. Seed 1, one batch per fixture. The rc.2 worker and each rc.3 revision's worker first ranked the original 69 prompts, then the original 37 boundaries. A different worker for each expanded revision handled the mixed packet, followed by the new prompts. The expanded fixtures overlap in intent. Do not pool them. The packets test explicit selection in a batch. They cannot measure a particular host's invocation behavior.

| Fixture | rc.2 | First expanded draft | rc.3 |
| --- | ---: | ---: | ---: |
| Original forced top choice | 65/69 | 64/69 | 65/69 |
| Original boundary cases | 37/37 | 37/37 | 37/37 |
| New primary routes, six router and four boundary | unavailable | 10/10 | 10/10 |
| [Mixed packet](../open-set.jsonl), specialist chosen correctly | unavailable | 12/12 | 12/12 |
| Mixed packet, unnecessary activations | unavailable | 0/12 | 0/12 |

The draft routed p031 to context fundamentals. The request concerns moving material out of a large prompt into on-demand file reads. The filesystem skill described log offload and scratchpads but gave no migration procedure. We added one, adjusted its description and repeated the comparison on the same fixtures. This is a development observation. Prompt reuse and model variability prevent attributing the change to that edit.

### Paired counts and errors

On the common forced-choice set, the final primary match count for every skill equals [its rc.2 count](rc2.md#per-skill-primary-matches-on-the-original-router). Only filesystem-context changed in the first draft, from 4/4 to 3/4 and back to 4/4. On new prompts each new route matched 5/5 across the two sources. No packet included a choice marked rejected.

| Cases | Primary label | Actual choice in each final catalog | Interpretation |
| --- | --- | --- | --- |
| p045 and p047 | context-fundamentals | project-development | Unrelated requests forced into the catalog |
| p046 | tool-design | project-development | Formatting requires no specialist |
| p048 | advanced-evaluation | latent-briefing | Listed secondary for a cache ablation |

The mixed packet includes those three ordinary requests and nine other negative controls. It also allows abstention on specialist requests. Both expanded trials had zero such misses. The four original forced-choice errors remain visible for replication.

## Reproduce grading

Run from the checkout. The commands check the [catalogs and predictions](rc3-captures.json) against fingerprinted labels and verify unchanged seed files, assigned conditions and negative controls. They do not repeat inference.

```sh
python3 -m unittest researcher.scripts.tests.test_activation_cases.PublishedTrials
python3 -m unittest researcher.scripts.tests.test_effectiveness.TaskVerifierTests.test_offline_composition_captures_and_counterexamples
python3 -m unittest researcher.scripts.tests.test_collection_replay
```

SPEC-003 snapshots used an explicit allowlist of entrypoints for routing and of the selected skill directories' entrypoints, guides and scripts for the decision trial. The evaluator and benchmark paths were locked. These are tree digests, not proof of execution or access controls.

| Snapshot | SHA-256 |
| --- | --- |
| rc.2 entrypoints | `570c42abd6f8ed5bfc62af3ae9656d8335fee00b0ac7ff40055c061d67f16c02` |
| First expanded entrypoints | `5c88a8d5b47143fe9aa35354550b714a0298b39e90d6605355a2a9b8baf34f27` |
| rc.3 entrypoints | `6ab86186c6c8a0ac1555ad78e10a8e2db7e596caff62a8f90ba093b0ad08a115` |
| Previous pair | `a50c8e7d306a88be83d85c0ed5e3e204662114f31457f53052632b32f9ba6837` |
| Retrieval only | `6dfa9b8cd3ab27f9c203bacecc126c702bb6f6b93fa18eb3a829845baf1cef33` |
| Steering only | `b033bd6a70b924ac9c927b4e2335d44167bc848b3f189e5d84df3aeb8a3c97ef` |
| New pair | `c31f1cccd3dbb93ae132cd83fa01978bc60c0d6830218ecbaed6af949c6dc5d2` |
