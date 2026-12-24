# Source Registry

Use this registry to decide what an autonomous researcher should monitor, what evidence is admissible, and what should be rejected before spending evaluation tokens.

## Priority Sources

| Tier | Source Class | Examples | Use |
| --- | --- | --- | --- |
| 1 | Peer-reviewed papers and major preprints | arXiv, OpenReview, conference proceedings | New mechanisms, benchmark results, ablations |
| 1 | AI lab engineering and research posts | OpenAI, Anthropic, DeepMind, Google Research, Meta, Microsoft, Cohere, Mistral, xAI | Production patterns, model behavior, agent architecture |
| 1 | Reproducible public code and benchmarks | GitHub repos, benchmark harnesses, leaderboards with logs | Harness design, validation methodology, implementation patterns |
| 2 | Infrastructure and agent product teams | Cursor, Vercel, LangChain, Cognition, Ramp, Prime Intellect, Modal, Browserbase | Operational lessons and system design patterns |
| 2 | Recognized practitioner deep dives | Maintainers, researchers, benchmark authors with public track record | Field reports and failure modes |
| 3 | Newsletters, summaries, podcasts, videos | Technical summaries with source links | Discovery leads only; evaluate primary sources before accepting |

## Exclusion Rules

Reject or defer sources that match any of these patterns:

1. Anonymous or unverifiable author with no primary evidence.
2. Vendor marketing with no mechanism, artifact, metric, or reproducible claim.
3. Basic tutorials that restate prompt engineering or RAG fundamentals.
4. Claims based only on screenshots, demos, or private anecdotes without enough detail to implement.
5. Content whose main insight is already covered in the repo without new evidence, failure modes, or implementation detail.

## Monitoring Queries

Use these query families when running web or paper discovery:

- `context engineering agent systems tool design evaluation memory compression`
- `harness engineering AI agents eval harness agent loop scratchpad`
- `autonomous research agent self improving agents experiment loop`
- `LLM agent evaluation rubric source quality citation accuracy`
- `agent memory durable scratchpad file system state`
- `AlphaEvolve FunSearch autoresearch autonomous experimentation`
- `OpenAI Anthropic Cohere DeepMind agent engineering blog`

## Follow a failure across publications

Use the [release study](../docs/skill-design-and-evaluation.md) as a worked example. Begin with the observation that could change a decision. Pair the most promising result with a simpler baseline, replication or failure report. Look for negative results and differences in model, task, budget, judge and deployment. Record the original version and which later revision you evaluated.

| Failure | Search for | Evidence to extract |
| --- | --- | --- |
| A restarted worker repeats a write | Acknowledgment loss, delayed retries, lease fencing, idempotency expiry | Exact request identity, guarantee lifetime, enforcement point, observable final state |
| Multiple agents agree on a wrong fact | Source dependence, frequency bias, retrieval conflict, correction | Original observation, derivative paths, contradicted revision and comparison after changing the number of copies |
| Retrieval succeeds but synthesis fails | Distributed evidence, aggregation, position and length ablations | Which facts were visible, matched distractors and multi-step task outcome |
| A model compacts too early | Model-driven context management, timing ablations, reopen cost | Baseline, budget pressure, model, API uptake and task success after reopening |
| A skill helps one agent and hurts another | Skill utility, harness interaction, negative transfer | Same tasks and model, alternate host, exposure, observed reads and failures per condition |

Search alphaXiv, arXiv and conference indexes for leads. Resolve a mirror, commentary and a paper revision to one origin before counting independent support. Follow citations to the method, supplementary material and released implementation. A paper that changes no decision may still provide a useful counterexample for an existing skill. Distinguish this from a proposal for a new mechanism.

The default discovery command reads [manual seeds](discovery/manual-seed.jsonl). Check candidates with `python3 researcher/scripts/loop_discover.py --dry-run`. A queued URL has no evaluation or novelty verdict. For long documents, confirm that retrieval reached the supporting passage before marking the evidence complete.

## Source Metadata

Every candidate source must record:

```yaml
url: ""
title: ""
author_or_org: ""
published_at: ""
source_type: "paper | engineering_blog | documentation | benchmark | code | talk | other"
retrieval_status: "retrieved | partial | failed"
primary_or_secondary: "primary | secondary"
candidate_reason: ""
```

## Refresh Cadence

- Weekly: lab blogs, arXiv/OpenReview, public benchmark repos, and active engineering blogs.
- Monthly: older source revalidation for volatile claims, especially model-specific thresholds and benchmark numbers.
- Before PR: re-fetch every cited source and confirm the evidence still supports the proposed skill change.

## Acceptance Biases To Avoid

1. Do not accept a weak artifact because the organization is famous.
2. Do not reject negative or failed experiments if they reveal a practical failure mode.
3. Do not overvalue long reports. The target is implementable mechanism density.
4. Do not accept benchmark claims without checking evaluation setup, baselines, and limitations.
5. Do not treat secondary summaries as sources of truth when primary sources are available.
