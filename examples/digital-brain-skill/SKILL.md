---
name: digital-brain
description: "Use a personal workspace to prepare a meeting, draft in the owner’s voice, capture an idea or review weekly commitments against recorded activity."
---

# Work from the owner's records

Open the relevant module first. Read only the records needed for this request. A sample row or a template explains the layout and supplies no facts about the owner.

| Request | Start here | Return |
| --- | --- | --- |
| Draft a post or bio | [Voice](identity/voice.md), then [positioning](identity/brand.md) or [bio variants](identity/bio-variants.md) | A draft in the requested format with unverified claims marked for review |
| Capture an idea or plan publication | [Content workflow](content/CONTENT.md) | The idea, source and next step, or the proposed calendar change |
| Prepare a meeting | [Network records](network/NETWORK.md), then [open items](operations/todos.md) | Last confirmed interaction, commitments, unresolved questions and proposed agenda |
| Review the week | [Operations](operations/OPERATIONS.md) | Progress against goals, evidence, overdue decisions and proposed priorities |
| Develop a research note | [Knowledge](knowledge/KNOWLEDGE.md) | A source-linked note separating observation from interpretation |

Use the [identity guide](identity/IDENTITY.md) to resolve conflicting profiles. Prefer the owner's current instructions over sample phrasing. If the voice file is blank, work from supplied writing or label the draft provisional. Keep private contact details out of public copy. Drafting, scheduling and sending require different permissions.

## Check who made the commitment

Suppose a calendar invite names Alex. Two contacts share that first name. Match the invite address to a contact ID before joining interactions. If neither matches, give the meeting time and public agenda, and leave the private history out.

A note saying “Alex offered to send the figures” supports an open question. It does not establish delivery. Look for a receipt or later message before marking the item complete.

## Record only requested changes

For an authorized update, follow the module's schema and write rules. Check for an existing ID before appending a new record. Keep previous events when correcting a log. Reopen the record and check that unrelated entries survived.

For a weekly review, the [local scripts](agents/AGENTS.md) summarize files on disk. Run `npm run weekly-review` from this example directory and inspect the underlying dated rows for any missing interval. A week with no recorded activity may simply be a week with no entries.
