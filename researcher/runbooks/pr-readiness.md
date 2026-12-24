# PR Readiness Runbook

Use this checklist before an autonomous researcher prepares a PR.

## Required Artifacts

- [ ] Source evaluation JSON exists and matches `../templates/source-evaluation.json`.
- [ ] Skill proposal exists and names the target path.
- [ ] Skill proposal records novelty-check command, verdict, max mechanism overlap, and top mechanism overlaps.
- [ ] `validate_run.py --run-dir <run>` passes and `run-state.json` is at `pr_ready` or `closed`.
- [ ] Mechanism proposals are either promoted, rejected, or explicitly deferred with rationale.
- [ ] Research thread records discovery, evaluation, and draft decisions.
- [ ] All cited sources were retrieved successfully.
- [ ] Rejected or partial sources are recorded as gaps, not cited as evidence.
- [ ] Human review notes are included when any rubric routes to `HUMAN_REVIEW`.

## Skill Structure Checks

- [ ] New or changed `SKILL.md` has YAML frontmatter with `name` and `description`.
- [ ] Skill directory name matches `name`.
- [ ] `SKILL.md` is under 500 lines.
- [ ] The name and description distinguish the owner's task from a near miss.
- [ ] The first paragraph starts the work. The example demonstrates a consequential choice and its verification.
- [ ] Compare the earlier version and its references. Identify the observation that would reverse the decision, the evidence a successor needs and the failure that would force a stop.
- [ ] Test the example with its real helper in a clean copy. Change one fact and rerun the check. Preserve an unaffected case.
- [ ] Identify the exact candidate used in the outcome test. Label any later edits and repeat checks they could affect.
- [ ] The installed package resolves every link. Run `python3 researcher/scripts/package_skills.py` before distribution.
- [ ] A reviewer can locate the original evidence for volatile claims.

## Sync Checks

For a new skill, update the following files.

- [ ] `README.md` and any version-pinned install commands
- [ ] root `SKILL.md`
- [ ] `.claude-plugin/marketplace.json` with explicit skill paths
- [ ] `.claude-plugin/plugin.json` with matching plugin identity and version
- [ ] `.plugin/plugin.json` when description or version needs to reflect the new scope
- [ ] `CLAUDE.md` and `CONTRIBUTING.md` if authoring or packaging rules changed

## Review Checks

- [ ] The proposal explains why this is not duplicate content.
- [ ] The proposal cites accepted mechanisms that overlap and explains why the delta is still needed.
- [ ] The PR body lists risks and gaps.
- [ ] The test plan includes deterministic structure checks and a matched outcome check with a plausible failure. Disclose missing evaluations.
- [ ] Schema evidence was refreshed before inventory and both checks pass.
- [ ] `python3 -m unittest researcher.scripts.tests.test_skill_frontmatter` passes.
- [ ] `python3 researcher/scripts/validate_platform_compat.py --require-reference-validator` passes.
- [ ] `python3 researcher/scripts/validate_repo.py --strict` passes.
- [ ] `python3 researcher/scripts/skill_health.py --strict --no-history` passes.
- [ ] Check catalog coverage, review paired selection errors and verify outcomes separately. Record unrun trials.
- [ ] The PR body states that merge requires human approval.
- [ ] No secrets, credentials, or private source material are included.

### Record reviewed decisions

Defer promotion until a reviewer has decided the batch and an authorized commit contains the accepted source. The [promotion command](../mechanisms/README.md) checks the owning entrypoint and reviewed target against the same commit. The reviewer must verify the actual behavior and the evidence supporting it. Naming a reviewer records an assertion and cannot authenticate approval.

After promotion, immediately add the accepted IDs to the owning skill's `mechanism_ids` in `researcher/corpus/index.json`. Regenerate schema evidence and inventory in that order. Check the resulting diff for a corresponding ledger event per decision, a registry row per acceptance and no reference to ignored runs. Keep pending candidates out of public records.

### Review inherited mechanisms

Check whether each accepted mechanism is a local design choice or a claim about a particular implementation. For example, `context-budget-readout-nudges` describes clamping the calibration ratio. The [pinned CLM controller](https://github.com/facebookresearch/context-language-models/blob/18dc11115f50f261233c5bba7937834491e307e8/clm/clm_harness/utils/budget.py#L167-L169) discards outliers. Use the [pinned reproduction notes](../../skills/self-managed-context/references/harness-protocol.md) to reproduce it. A reviewer must decide whether to amend the local mechanism. Keep the accepted history intact.

## Stop Conditions

Stop before PR creation when:

1. Any source was not retrieved but is needed for a claim.
2. A rubric changed during the same run and no independent review occurred.
3. Manifest sync is ambiguous.
4. The draft adds a new skill but activation scenario or mechanism overlaps strongly with an existing one.
5. The specific branch, commit, push or PR action lacks explicit approval.
