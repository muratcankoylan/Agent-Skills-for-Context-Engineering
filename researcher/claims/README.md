# Claim Provenance

A numerical result belongs to a task, model, comparison and measurement method. Before using one in a skill, check the original passage and preserve those limits. Record changes in the [claim index](index.jsonl) and map each ID to its [owning skill](../corpus/index.json).

For example, a study comparing two benchmark suites can establish how often an event occurred in each. If tool access and task difficulty also changed, the difference cannot isolate the effect of exposing a scorer. Keep the observed counts and distinguish the competing explanations.

Each line in `index.jsonl` records:

- `claim_id`: stable identifier
- `claim_text`: concise statement of the claim
- `owning_skill`: skill that uses the claim
- `section` gives the skill-relative file and exact heading, for example `SKILL.md / Protect the decision` or `references/evidence.md / Study design`. CI checks that the heading exists and that the owner indexes the claim. A reviewer verifies that the passage supports it.
- `source_url`: upstream source
- `retrieved_at`: date or run artifact that captured the source
- `evidence_strength`: `primary`, `secondary`, `anecdotal`, or `derived`
- `volatility`: `low`, `medium`, or `high`
- `last_reviewed`: date or run ID for the latest review

High-volatility claims should be reviewed before release-sensitive updates and after major model or provider changes.
