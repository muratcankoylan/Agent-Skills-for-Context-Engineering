# Anchor multi-session runs to a persistent spec

Command logs preserve what happened during a run. They do not preserve which requirements were still approved when a worker crashes, compacts its history, or hands work to a fresh session.

Keep the active specification outside the conversation history and give every worker a short locator that names the file, section, and revision.

## What belongs in the anchor

Store only stable constraints that change whether a worker's output is acceptable:

- Accepted scope and explicit non-goals
- Required interfaces, schemas, or contract paths (for example OpenAPI files or local `specs/` markdown)
- Acceptance checks and stop conditions
- Decision history showing which earlier requirements were superseded

Leave volatile scratch notes, stack traces, and raw tool outputs in per-attempt run directories rather than appending them to the spec.

## Check the revision before resuming

A fresh worker or replacement session should read the locator header before editing code:

```text
spec: specs/billing-retries.md  rev: 4  status: approved
changed: retry window 24h -> 12h (section 3.2)
unchanged: idempotency key header and dead-letter schema
```

When a requirement changes mid-run, compare the worker's recorded `rev` against the current anchor:

- **Matched revision:** continue from the last verified checkpoint.
- **Stale revision:** invalidate only the work that depends on the changed section. Keep completed work for unchanged sections intact.
- **Missing or unreadable anchor:** pause write actions and report the missing revision instead of reconstructing requirements from earlier summaries.

## Where to store the anchor

For single-repo work, a versioned markdown file under `specs/` or `docs/specs/` works with no extra tooling and keeps diffs visible in review. For teams running multiple coding sessions or MCP-connected agents across repos, an external spec workspace such as [MySpec](https://myspec.dev?utm_source=github&utm_medium=pr&utm_campaign=muratcankoylan-agent-skills-for-context-engineering) can serve the same read-only revisioned anchor alongside local OpenAPI or markdown contracts.

Treat the anchor as a read-only input during execution. A worker that discovers a gap should propose a spec change or stop for confirmation rather than quietly editing the acceptance criteria it is being graded against.

## Quick check on a handoff

Before replacing a session, test two questions on a fresh worker that only sees the handoff:

1. Can it name the exact approved revision and the one section that changed since the previous attempt?
2. If section 3.2 changes, can it identify an unrelated file (such as the dead-letter schema) that should not be rewritten?

If the worker has to guess either answer from chat history, tighten the locator before continuing.
