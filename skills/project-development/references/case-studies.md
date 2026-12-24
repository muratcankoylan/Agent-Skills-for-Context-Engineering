# Project decisions from four implementations

Each project changed several parts of a working system. Pick a decision you can isolate, preserve the current pipeline as a baseline and use the [recovery and budget checks](pipeline-patterns.md) on both versions. Historical costs, staffing and concurrency describe the original teams.

| Observed failure | Comparison |
| --- | --- |
| Rendering a report repeats inference | Replay from the saved response and check attribution. |
| Queries use the wrong join | Repair the definition, then test a smaller catalog. |
| Planning consumes the work budget | Compare per-turn updates with updates after a change. |
| Parallel searches duplicate evidence | Count distinct supported findings through final review. |

## Can an independent item be processed in stages?

[Karpathy's HN Time Capsule](https://github.com/karpathy/hn-time-capsule) collects an old Hacker News front page, article content and comment trees. The model assesses predictions with hindsight. The pipeline stores prompts and responses per article, extracts commenter grades and builds an HTML report. This separates a paid analysis step from cheap changes to parsing and presentation.

**Transfer test.** Pick a discussion with an unavailable article and a comment that was conditional. Replay the parser against a saved response. Check speaker attribution and whether the analysis distinguishes a prediction from a hypothetical. A parsed grade establishes only that a value could be extracted. A factual retrospective needs dated evidence for the eventual outcome.

## Are specialized tools compensating for missing documentation?

[Vercel's d0 report](https://vercel.com/blog/we-removed-80-percent-of-our-agents-tools) describes an internal text-to-SQL system. A redesign exposed a documented semantic layer for exploration while keeping query execution separate. The team reported better completion with less time, fewer steps and fewer tokens on a small internal comparison (claim-project-development-vercel-d0-reduction). The redesign changed multiple parts of the system.

**Transfer test.** Have the existing system answer a known question after correcting a missing join definition. Then simplify schema discovery on the same documentation and rerun the question plus unseen variants. Keep data access, query limits and the reference answers fixed. If documentation alone fixes the issue, a new execution environment may add unnecessary risk.

## How much state should stay in the next request?

[Peak Ji's account of Manus](https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus) describes a stable prompt prefix, file-backed observations and a task list refreshed during work. [Lance Martin's later notes from a conversation with Ji](https://rlancemartin.github.io/2025/10/15/manus/) describe a shift toward a planner after list maintenance consumed substantial effort. Even within one product, the preferred technique changed.

**Transfer test.** Compare refreshing the plan at every turn with updating it only after a meaningful state change. Track missed constraints, redundant calls, actual cache usage and elapsed time. For offloaded evidence, try reopening the original revision with current permissions. A URL alone may return changed content. Cached prompts cannot authorize an action or establish that a source is still current.

## Will parallel research repay its coordination cost?

[Anthropic's research system](https://www.anthropic.com/research/multi-agent-research-system) uses a lead agent to divide searches, workers to explore independent directions and a separate citation step. Its example of finding board members across many companies illustrates a natural partition. A task where each observation determines the next search has a different dependency structure.

**Transfer test.** Compare one agent and a team at matched total spend. Give both the same evidence cutoff and allowed sources. Measure distinct supported findings, duplicate research, unresolved conflicts, citation errors and elapsed time through final synthesis. Charge worker retries and verification to the team. If a faster draft leaves enough unresolved claims to slow final review, measure the time to an accepted report.
