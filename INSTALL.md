# Install Agent Skills for Context Engineering

Choose one skill to try on a recent failure, or install the collection once. Each directory under `skills/` works independently. The [decision map](SKILL.md) lists the available procedures. Keep the scripts and references beside their instructions. Review scripts before running them.

## One skill in a project

Start in the project where you want your agent to use the skill. Set `collection` to the extracted directory containing this file. Use the project directory your host reads.

| Host | Project directory |
| --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `.agents/skills` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills` |
| [Cursor](https://cursor.com/docs/context/skills) | `.cursor/skills` |

This example installs the [recovery procedure](skills/runtime-continuity/SKILL.md) for Codex. It leaves an existing installation in place.

```sh
collection=/absolute/path/to/extracted/collection
target=.agents/skills
skill=runtime-continuity
mkdir -p "$target" &&
  test ! -e "$target/$skill" && test ! -L "$target/$skill" &&
  cp -R "$collection/skills/$skill" "$target/"
```

Open a fresh session in the project. Check that the skill appears once and run this read-only exercise.

> Use `$runtime-continuity`. A worker lost the reply to operation O41. The only receipt is for O40. The queue is empty and its index can lag. The original key has expired. What can the next worker verify? Do not send anything.

The agent should keep O41 unresolved and look for the matching destination record. Give it a confirmed receipt for O41 with the original account, revision and request. It should now record completion and skip the retry. If the agent gives the same advice twice, inspect the files it read.

## The collection in Claude Code

For a local [marketplace](https://code.claude.com/docs/en/plugins/install), replace the path in the first command with the directory containing this file. Run both commands in Claude Code.

```text
/plugin marketplace add /absolute/path/to/extracted/collection
/plugin install context-engineering@context-engineering-marketplace
```

Check the installed plugin and version in `/plugin`. The packaged [marketplace](.claude-plugin/marketplace.json) lists the skills explicitly. For hosts that accept [Open Plugins](https://open-plugins.com), the [manifest](.plugin/plugin.json) points to the same directory.

## Your own harness

Expose skill names and descriptions during selection. Load the chosen file in the context of the current request. Resolve links relative to that file, inside its installed folder. Record the revision loaded, the files read and the operation observed at the destination. Grant tool access through your runtime. A skill cannot authenticate a sender or revoke a worker's lease.

For a self-contained example, the optional [offline replay](REPLAY.md) uses Python 3.10 or later. Installing instructions alone requires no Python environment.

## Upgrade or roll back

Back up local edits outside every discovery directory. Try the replacement in a clean project and repeat the receipt check. Replace the full skill directory or plugin together. If the new version fails, restore the previous copy and check which revision the host loads. Keeping two copies in different discovery paths can make a rollback look successful while the wrong instructions are still active.
