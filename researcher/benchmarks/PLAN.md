# How to evaluate a skill

The question for a release is whether exposing a specific skill revision changes what the agent accomplishes at an acceptable cost. Record the model, host, permissions, tools, input distribution and budgets. A routing decision and a task outcome are separate observations.

| Stage | Question | Available now |
| --- | --- | --- |
| 0 | Can invalid proposals, inconsistent evidence or damaged packages pass? | [Adversarial scenarios](scenarios/adversarial.jsonl) and repository validators |
| 1 | Does an installed skill have the required structure and resources? | [Package checks](../scripts/skill_health.py) and reference validation |
| 2 | Does the model rank the intended skill above its neighbors? | [Router](sdk-runner/README.md), [fixtures](router/prompts.jsonl) and dated reports |
| 3 | Does the skill change behavior on real tasks? | [Captured-answer graders](effectiveness/README.md) and a plan generator. Automated agent execution is unavailable. |
| 4 | Do skills together improve the result beyond either alone? | [Offline composition pilot](router/results-published/rc3.md) and a proposed follow-up below |

Use the [generated inventory](../generated/corpus-summary.md) for current counts. The [release study](../../docs/skill-design-and-evaluation.md) describes the small exploratory pilot, including its ceiling effect. Do not combine those attempts with a confirmatory study.

## Stage 0 and 1

Run the [CI checks](../../.github/workflows/validate.yml) from a clean copy, including negative tests. Check a skill alone in each layout. Verify the manifests agree, then try loading the package in the intended host. A copied directory can pass layout checks yet fail host discovery.

`skill_health.py --strict --no-history` checks metadata, instructions outside code and headings, the line ceiling, direct links to packaged resources, known claim IDs and coverage by primary cases. It flags the retired activation heading. There is no required body outline. `package_skills.py` rebuilds and checks the distribution, including links between references. A reviewer tests whether the content can guide a real decision.

`check_activation_cases.py` without predictions checks the inputs only. It rejects repeated prompts, missing primary coverage, unknown skills, conflicting labels and duplicate descriptions. Only independent responses can support claims about selection. Use the [blind catalog comparison](router/README.md) for a quick paired exercise or the isolated SDK runner for repeated calls.

## Stage 2

Freeze both catalogs, the routing prompt, labels, grader and paired seed. The SDK runner presents names and descriptions in shuffled order and asks for a ranking with project settings disabled. It starts each attempt in a fresh, empty working directory. Run only on an isolated copy with no sensitive data or answer keys accessible. A settings flag is not a filesystem sandbox. This forced choice does not test abstention, actual host discovery or use of the body. The separate [mixed packet](router/open-set.jsonl) permits abstention in a batch. It still cannot establish host behavior.

For a description edit, run the old and new revisions on identical prompts first. For a new skill, compare existing routes on the common prompt subset with the old and expanded catalogs. Evaluate new routes on a separate labeled set. An absent skill cannot be a target in the old catalog. Record prompt, expected owner, acceptable alternatives, rejected routes and reason. Freeze labels before looking at predictions. Cover reversed near misses. Separately check ordinary requests for unwanted activation in a host that can abstain.

Report per-model top-1 and top-3 over attempted items, the finished fraction and conditional accuracy on usable responses. Break down format failures, cancellations and provider errors. Disclose planned items missing entirely. Report per-skill numerators and denominators and inspect the confusion matrix. Compare matched prompt/model/replication tuples. Changing the scoring protocol requires rescoring both arms consistently. Avoid attributing a change to descriptions when the model, catalog or fixtures also changed.

The [May baseline](router/results-published/2026-05-15.md) stopped at 566 of 600 planned attempts. The [revised](router/results-published/2026-05-15-v2.md) and [follow-up](router/results-published/2026-05-19.md) sweeps used an earlier catalog. Treat them as historical observations.

## Stage 3

The [decision review](effectiveness/retention/README.md) asks whether an agent can identify a rule when the prompt supplies the facts. The [recovery exercise](effectiveness/recovery/README.md) tests a different failure. A worker can return a plausible status while duplicating a notice. Inspect the recorded calls and destination effects as well as the answer. Both are exploratory development exercises. Reserve unfamiliar tasks for any confirmatory comparison.

### Specify the experiment before running

1. Start with a real failure and state the changed decision. Define success as a check on the resulting artifact or external state. Include preservation of existing work and a critical failure that cannot be offset by a higher average. Keep constraints on process only when the process matters, such as permission checks or a forbidden write.
2. Separate public regressions from held-out task families. Vary inputs, wording, distractors and failure locations. Include near misses, cases where no skill should help and examples requiring abstention. Avoid embedding the proposed solution in the task. Pilot for ambiguity and ceiling effects. Freeze revisions and a fresh holdout before confirmation.
3. Use the same base model, host, tool behavior, starting state and resource limits for paired trials. Freeze each candidate under a SPEC-003 editable-surface policy and retain a receipt. Keep trusted scorers, references and hidden tests outside the writable and readable agent workspace. Restore a fresh state each time. Record the actual skill package made available and whether its instructions were read. Measure both availability and explicit use in separate experiments.
4. Randomize order within each task and version block. Start with at least three replications per condition for a variance pilot. Determine the number of independent tasks from the smallest useful effect, observed variation and cost. Adding repeated attempts on one easy task cannot substitute for more tasks.
5. Capture failures and timeouts. Record task ID, revision, model, settings, seed, condition, repetition, input and tool versions, completion status, verifier result, run duration, per-call usage, cost and all side effects. Keep private data under the [export policy](../../governance/export-policy.yaml). Use redacted traces to explain disagreements. A missing measurement remains unknown.

### Conditions

| Arm | Material available | Purpose |
| --- | --- | --- |
| `control` | No project skills, `settingSources: []` | Measure baseline ability |
| `target` | Target alone | Estimate incremental value |
| `negative` | An unrelated skill | Detect generic context or setup effects |
| `full` | Entire catalog | Detect interference or discovery failures |
| `target_plus_one` | Target and a specified related skill | Test a proposed handoff |
| `target_plus_unrelated` | Target and an unrelated skill | Check for interference |

For project conditions use only a curated `.cursor/skills/` and `settingSources: ["project"]`. Check for incidental project rules. If comparing a rewrite, add a matched previous-body arm with identical description. This arm is separate from the six-condition forecast. Predefine the extra skill for each mixed arm. The planner counts combinations only. Budget and authorize any future live experiment separately.

### Analysis

Use paired differences in task success as the primary comparison. Average repetitions within each task, then weight independent tasks equally unless a deployment distribution was specified in advance. Report the paired wins, losses and ties and stratify by model and task family. For sufficiently many independent tasks, bootstrap paired task clusters for a 95% interval. Keep correlated variants together. For tiny pilots display each pair and omit inferential claims. Label exploratory comparisons and adjust for multiplicity when testing many effects.

Count assigned trials that fail to complete in the primary reliability measure. Report infrastructure outages separately and conduct a predeclared sensitivity analysis. Distinguish at-least-one success across repeated attempts from consistently succeeding on every attempt. Report wall time, peak input, total consumption across retries and workers, and total spend per successful completion including failures. Compare quality before savings. A failed critical invariant blocks adoption until reviewed.

Use exact checks for objective state. For subjective outcomes, blind reviewers to condition, calibrate against independent human judgments and judge both presentation orders. Report disagreements and abstentions. Escalate conflicting orders for review. Do not reward longer answers or require a specific sequence of calls unless it is part of the task.

## Stage 4

Compare control, A, B and A+B on a task that actually needs both decisions. For example, a successor receives conflicting reports of an external write. Verify that the agent groups derivative reports, selects evidence for the exact operation, and proceeds only where ownership and delivery terms allow. Reverse the skill order. Compare A+B with each individual skill, track the intermediate artifact and price the extra calls. A successful combined run alone cannot show that both skills contributed.

## Release decision

Publish a scoped result with exact revisions, failure counts, denominators, paired changes, uncertainty, costs, exclusions and the check that would reverse the decision. Retain the previous version for rollback. If only structure or grading was tested, say so. Validate behavior again when the model, host, permissions, grader or workload changes.
