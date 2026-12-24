# Review a proposed mechanism

A mechanism records a change in what an agent does. Compare the decision, the evidence that changes it and the failure it prevents with existing [registry entries](registry.jsonl). Two proposals with different titles can describe the same behavior.

Start with the [proposal template](../templates/mechanism-proposal.jsonl) in the run's `proposals/mechanism-proposal.jsonl`. Give each mechanism a stable lowercase, hyphenated ID. Name the owning skill, activation scenario, behavior change, failure modes and evidence. For evidence, use known claim IDs, public HTTP(S) source URLs or repository paths to committed files. Keep private material out of the public rationale.

## Record a decision

1. Complete the [run checks](../runs/README.md) through `validate-run`. Leave `status_recommendation` at `candidate` while waiting for human review. A candidate blocks the entire batch.
2. Have the reviewer set each decision to `accepted` or `rejected` and explain why in `review_rationale`. For acceptance, the owning skill's entrypoint and the proposal's single target file must already be committed and match the bytes at `HEAD`. Any commit requires separate approval. The target can be the entrypoint or a resource under that skill.
3. From the repository root, set `run` to the run directory and `reviewer` to the person who made the decision. Run the command with the development dependencies installed.

```sh
python3 researcher/scripts/research_loop.py promote-mechanisms --run-dir "$run" --reviewed-by "$reviewer"
```

The command checks the batch before writing. It records accepted mechanisms in the registry and [accepted ledger](ledgers/accepted.jsonl). Each promotion names the reviewer, rationale, source commit and source path. Rejections go only to the [rejected ledger](ledgers/rejected.jsonl). A rejection-only batch closes the run as rejected. A reviewer must still assess whether the committed source implements the proposed behavior.

Immediately add each accepted ID to the owning skill in [the corpus index](../corpus/index.json). Regenerate schema evidence before the inventory, then check the [release checklist](../runbooks/pr-readiness.md).

```sh
python3 researcher/scripts/validate_schemas.py --write
python3 researcher/scripts/build_inventory.py --write
python3 researcher/scripts/validate_repo.py --strict
```

## Recover after an interruption

The CLI serializes research commands with a file lock. Each file replacement is atomic. An interruption between replacements can leave part of a batch on disk. Inspect the registry and both ledgers against the original decisions before retrying. Check the recorded commit and path, preserve existing events and reconcile missing records with a maintainer. Repeated mechanism or event IDs can block a retry.
