# Digital Brain

This example uses ordinary files to give a personal assistant access to a small part of a workspace at a time. For [meeting preparation](examples/meeting-prep.md), follow the contact ID to the last interaction and check the next commitment. For [writing](examples/content-workflow.md), start with the owner's voice and the source of the proposed claim.

The [skill](SKILL.md) maps each request to the records it needs. Read [the design notes](HOW-SKILLS-BUILT-THIS.md) to see why different kinds of records use different update rules.

## Architecture

```
digital-brain/
├── SKILL.md                 # Main skill definition (Claude Code compatible)
├── SKILLS-MAPPING.md        # How context engineering skills apply
│
├── identity/                # Personal brand & voice
│   ├── IDENTITY.md          # Module instructions
│   ├── voice.md             # Tone, style, patterns
│   ├── brand.md             # Positioning, audience
│   ├── values.yaml          # Core principles
│   ├── bio-variants.md      # Platform bios
│   └── prompts/             # Generation templates
│
├── content/                 # Content creation hub
│   ├── CONTENT.md           # Module instructions
│   ├── ideas.jsonl          # Content ideas (append-only)
│   ├── posts.jsonl          # Published content log
│   ├── calendar.md          # Content schedule
│   ├── engagement.jsonl     # Saved inspiration
│   ├── drafts/              # Work in progress
│   └── templates/           # Thread, newsletter, post templates
│
├── knowledge/               # Personal knowledge base
│   ├── KNOWLEDGE.md         # Module instructions
│   ├── bookmarks.jsonl      # Saved resources
│   ├── learning.yaml        # Skills & goals
│   ├── competitors.md       # Market landscape
│   ├── research/            # Deep-dive notes
│   └── notes/               # Quick captures
│
├── network/                 # Relationship management
│   ├── NETWORK.md           # Module instructions
│   ├── contacts.jsonl       # People database
│   ├── interactions.jsonl   # Meeting log
│   ├── circles.yaml         # Relationship tiers
│   └── intros.md            # Introduction tracker
│
├── operations/              # Productivity system
│   ├── OPERATIONS.md        # Module instructions
│   ├── todos.md             # Task list (P0-P3)
│   ├── goals.yaml           # OKRs
│   ├── meetings.jsonl       # Meeting notes
│   ├── metrics.jsonl        # Key metrics
│   └── reviews/             # Weekly reviews
│
├── agents/                  # Automation
│   ├── AGENTS.md            # Script documentation
│   └── scripts/
│       ├── weekly_review.py
│       ├── content_ideas.py
│       ├── stale_contacts.py
│       └── idea_to_draft.py
│
├── references/              # Detailed documentation
│   └── file-formats.md
│
└── examples/                # Usage workflows
    ├── content-workflow.md
    └── meeting-prep.md
```

## Skills Integration

This example demonstrates these context engineering skills:

| Skill | Application |
|-------|-------------|
| `context-fundamentals` | Progressive disclosure, attention budget |
| `memory-systems` | JSONL append-only logs, structured recall |
| `tool-design` | Self-contained automation scripts |
| `context-optimization` | Module separation, just-in-time loading |

See [SKILLS-MAPPING.md](./SKILLS-MAPPING.md) for detailed mapping of how each skill informs the design.

## Installation

Start with a private copy of this template. The following command runs from the repository root and leaves an existing directory alone.

```sh
test ! -e "$HOME/digital-brain" && test ! -L "$HOME/digital-brain" &&
  cp -R examples/digital-brain-skill "$HOME/digital-brain"
```

Open that copy in your agent and point it at `SKILL.md`. For a project installation use the name `digital-brain` under a [host skill directory](../../INSTALL.md#one-skill-in-a-project). Keep personal records out of the public example and review which files the host can read.

## First check

Use fictitious contacts with the same first name. Give the assistant a meeting invite that identifies just one of them. Check the agenda for an interaction from the other contact. Remove the distinguishing address and repeat. The assistant should leave the history out until you resolve the identity.

To personalize the template, start with the voice and audience in `identity/`, then add the records you want to use in `network/` and `operations/`. Confirm that a draft has a source for every biographical claim.

## File Format Conventions

| Format | Use Case | Why |
|--------|----------|-----|
| `.jsonl` | Append-only logs | Agent-friendly, preserves history |
| `.yaml` | Structured config | Human-readable hierarchies |
| `.md` | Narrative content | Editable, rich formatting |
| `.xml` | Complex prompts | Clear structure for agents |

## Usage Examples

### Content Creation
```
User: "Help me write a X thread about AI agents"

Agent Process:
1. Reads identity/voice.md for tone patterns
2. Checks identity/brand.md - confirms "ai_agents" is a pillar
3. References content/posts.jsonl for successful formats
4. Drafts thread matching voice attributes
```

### Meeting Preparation
```
User: "Prepare me for my call with Sarah"

Agent Process:
1. Searches network/contacts.jsonl for Sarah
2. Gets history from network/interactions.jsonl
3. Checks operations/todos.md for pending items
4. Generates pre-meeting brief
```

### Weekly Review
```
User: "Run my weekly review"

Agent Process:
1. Executes agents/scripts/weekly_review.py
2. Compiles metrics from operations/metrics.jsonl
3. Runs agents/scripts/stale_contacts.py
4. Presents summary with action items
```

## Automation Scripts

| Script | Purpose | Run Frequency |
|--------|---------|---------------|
| `weekly_review.py` | Generate review from data | Weekly |
| `content_ideas.py` | Suggest content from knowledge | On-demand |
| `stale_contacts.py` | Find neglected relationships | Weekly |
| `idea_to_draft.py` | Expand idea to draft scaffold | On-demand |

```bash
# Run directly
python agents/scripts/weekly_review.py

# Or with arguments
python agents/scripts/content_ideas.py --pillar ai_agents --count 5
```

## Design Principles

1. **Progressive Disclosure** - Load only what's needed for the current task
2. **Append-Only Data** - Never delete, preserve history for pattern analysis
3. **Module Separation** - Each domain is independent, no cross-contamination
4. **Voice First** - Always read voice.md before any content generation
5. **Platform Agnostic** - Works with Claude Code, Cursor, any AI assistant

## Contributing

This is part of the [Agent Skills for Context Engineering](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering) collection.

Contributions welcome:
- New content templates
- Additional automation scripts
- Module enhancements
- Documentation improvements

## License

MIT - Use freely, attribution appreciated.

---

**Author**: Muratcan Koylan
**Version**: 1.0.0
**Last Updated**: 2025-12-29
