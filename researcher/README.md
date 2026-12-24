# From a research finding to an agent skill

A researcher should be able to stop after reading a paper and let another agent resume without trusting a summary. This directory keeps the source, its assessment, the proposed change and the evidence for adopting or rejecting it. The workflow uses local files. The optional scheduler runs separately from the installed skills.

## Follow one decision

Suppose a paper reports that a new controller completes more tasks. Find out what the controller actually tracked. A record of completed retrievals and a list of unfinished work address different failures. The [long-horizon reference](../skills/long-horizon-prompting/references/research-evidence.md) distinguishes the two.

1. **Recover the evidence.** Record the source, revision, comparison, task and failure cases. A search result earns a place in the queue. Cite the passage only after successful retrieval. Use the [source registry](source-registry.md), [curation rubric](rubrics/content-curation.md) and [source record](templates/source-evaluation.json).
2. **Check novelty.** Compare the proposed decision with the [registry](mechanisms/registry.jsonl) and prior [rejections](mechanisms/ledgers/rejected.jsonl). Would the current skill already give the same instruction under the same conditions? A useful new example can belong in a reference even when there is no new mechanism.
3. **Write the test first.** Interrupt a batch after a side effect and before the checkpoint. Include an unaffected job. Decide how the verifier will detect both a duplicate effect and a worker that stops everything. Keep the verifier outside the candidate's editable files.
4. **Draft and compare.** Use the [proposal](templates/skill-proposal.md) and the [skill](rubrics/skill-change.md), [harness](rubrics/harness-change.md) or [pairwise](rubrics/pairwise-skill-revision.md) rubric. Preserve the earlier behavior that still matters. Record a regression even when the average improves.
5. **Review the result.** Link [claims](claims/index.jsonl) to their sources and the [corpus](corpus/index.json) to the owning skills. A human decides which techniques enter the [decision history](mechanisms/README.md). Keep rejected attempts so another researcher can see why they failed.

## Run or resume an investigation

The [operating runbook](runbooks/autonomous-research-loop.md) covers the commands. From the repository root, use a real source URL and title for a new run.

```sh
python3 researcher/scripts/research_loop.py init --title "$title" --url "$url"
```

Resume from the run's `run-state.json`. Read its `THREAD.md` for prior reasoning, then check the files behind the last transition. Advance through `research_loop.py` subcommands. Never edit state by hand.

```text
initialized -> retrieved -> evaluated -> proposed -> novelty_checked -> validated -> pr_ready -> closed
```

Review the [seed run](runs/README.md) for a worked example. It closed as reference material. A parked run needs a decision at its current step. The [continuous loop](runbooks/continuous-operation.md) handles queues, budgets, opt-in arXiv discovery and review handoffs. It does not run paid judges, merge proposals or publish releases.

## Check the right artifact

| Question | Evidence |
| --- | --- |
| Is a source strong enough to change a procedure? | Retrieved passage, competing explanation and [source assessment](templates/source-evaluation.json) |
| Is the proposal distinct? | [Novelty check](scripts/novelty_check.py) plus a review of overlapping decisions |
| Is a run ready? | `python3 researcher/scripts/validate_run.py --run-dir "$run"` and the [review checklist](runbooks/pr-readiness.md) |
| Do the published files agree? | `python3 researcher/scripts/validate_repo.py --strict` and the [generated inventory](generated/corpus-summary.md) |
| Is the installed copy usable? | [Package verification](scripts/package_skills.py) and [tests of the documented examples](scripts/tests/test_skill_examples.py) |
| Did a worker perform better? | [Outcome trials](benchmarks/README.md) on a [frozen candidate](artifacts/README.md) with independent observations |

## Boundaries

The [schema contracts](schemas/README.md) cover typed IDs, artifact references and freeze receipts. Use the [export policy](../governance/export-policy.yaml) and [export validator](scripts/validate_export.py) for public material. Keep private plans, raw traces, runtime queues and receipts out of the release.

Read the [research review](../docs/skill-design-and-evaluation.md) for the studies behind the current procedures and the [engineering history](insights/how-we-built-this.md) for the failures that led to these checks. A passing run establishes readiness for review. Branches, commits, PRs, pushes and merges require explicit approval.
