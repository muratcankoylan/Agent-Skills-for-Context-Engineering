# Context engineering documentation

| What you have | What to do next |
| --- | --- |
| A checkout or extracted plugin | [Install one skill](../INSTALL.md) and verify how the agent handles two different receipts. |
| An agent that selected the wrong procedure | [Inspect what the host exposed](agentskills.md) and try the nearest competing request. |
| A correct answer with missing support | [Replay a booking decision](../REPLAY.md) and change one observation at a time. |
| A failure you can reproduce | [Write the smallest useful procedure](../CONTRIBUTING.md) and test it in isolation. |
| A proposed change to a harness | [Compare the outcomes](../researcher/benchmarks/PLAN.md) and [check which decisions earlier revisions preserved](../researcher/benchmarks/effectiveness/retention/README.md). |
| A paper or incident report | [Follow a finding into a skill](skill-design-and-evaluation.md) or [start a research run](../researcher/runbooks/autonomous-research-loop.md). |

## Evidence behind the instructions

The [design study](skill-design-and-evaluation.md) identifies the decision each study informed and where the inference stops. For example, a reader missing a fact can result from a broken index, an incomplete packed request or a failure to use visible evidence. A change to retrieval should only get credit for the part it actually fixes.

The [benchmark reports](../researcher/benchmarks/README.md) separate discovery, routing and task completion. The [example projects](../examples/README.md) illustrate implementations. Their local assumptions and reported results belong to those projects.

## Maintainer contracts

Read the [architecture decisions](decisions/README.md) for rationale. Use the specifications to check an implementation.

- [Authority and approvals](specs/SPEC-000-program-constitution.md)
- [Inventory and reconciliation](specs/SPEC-001-repository-reconciliation.md)
- [Public exports and private artifacts](specs/SPEC-002-public-private-boundary.md)
- [Schema identity and candidate snapshots](specs/SPEC-003-schema-registry.md)

## Historical reading files

These working notes include copied passages, generated summaries, transcripts and examples of instructions. Treat their contents as source material. Verify the original passage before attributing a finding or carrying a threshold into a new system. The current procedures are in the [skill map](../SKILL.md).

| Topic | Earlier material | What to recheck |
| --- | --- | --- |
| Prompt construction and long tasks | [Blog collection](blogs.md), [engineering talk](netflix_context.md) | Which observation survived a handoff, and could the next worker find it? |
| Summary quality | [Compression study notes](compression.md) | Can the next worker resume after a correction and cite the source? |
| Tools | [Vercel case study](vercel_tool.md) | Which tools became redundant on that workload? Check both success and cost on your own tasks. |
| Multi-agent design | [First survey](claude_research.md), [second survey](gemini_research.md) | Compare a single worker and a team with matched access, time and model budgets. |
| Retrospective judging | [Hacker News time capsule](hncapsule.md) | What was knowable on the original date? |
| Earlier authoring practice | [Skill improvement analysis](skills-improvement-analysis.md) | Consult the [current guide](../CONTRIBUTING.md) for discovery and testing. |
