# Agent Skills format and host behavior

The [Agent Skills specification](https://agentskills.io/specification) defines the portable package. Use the [authoring guide](../CONTRIBUTING.md) for the checks specific to this repository. The [previous documentation snapshot](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering/blob/9f062cad10b9d2d46c0aa4206b025be6bb5a85b1/docs/agentskills.md) contains historical examples.

## What the host can see

| Decision | Information available | Check |
| --- | --- | --- |
| Select a skill | Host-dependent list of names, paths and sometimes descriptions | Inspect the installed catalog. Test a request with a plausible neighboring skill. |
| Carry out the request | Selected `SKILL.md` and the user's task | Try the task from the installed folder without the rest of the checkout. |
| Resolve a particular question | Authorized files or tools the worker actually opens | Trace one read or execution. Verify the input revision, outcome and side effects. |

Give each skill its own directory. The YAML `name` matches that directory. The `description` identifies the task for hosts that expose it. Place the instructions after the closing delimiter. The [worked example](../template/SKILL.md) has no bundle dependencies. The [compression procedure](../skills/context-compression/SKILL.md) links both a reference and an optional script.

When an installed skill appears to be ignored, distinguish a missing catalog entry, a wrong selection and a failed instruction. Check the loaded version and compare explicit invocation with automatic selection. A forced ranking can only answer the second question under its own presentation conditions.

- [Codex skill discovery](https://developers.openai.com/codex/skills/) describes the initial list and description settings.
- [Claude authoring guidance](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices) covers concise instructions and progressive disclosure.
- [OpenAI's evaluation example](https://developers.openai.com/blog/eval-skills) shows how to check outputs and action traces.
- [The benchmark plan](../researcher/benchmarks/PLAN.md) specifies controls for this collection.
