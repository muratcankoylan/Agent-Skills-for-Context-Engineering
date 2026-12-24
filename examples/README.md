# Examples

Each project is independent of the installable skills. Start with the artifact you want to inspect. The offline [booking replay](../REPLAY.md) requires only Python and the collection. The projects below have separate setup instructions.

| Project | Exercise | Limit |
| --- | --- | --- |
| [Digital brain](digital-brain-skill/README.md) | Follow a meeting request through an identity lookup, the last interaction and an outstanding commitment. | Use sample data. A template cannot establish a fact about a person. |
| [Instruction loading](instruction-surface-smoke-test/README.md) | Compare the report format and the answer across fresh sessions. | The saved results cover a specific host and version. Fresh sessions can incur model charges. |
| [Long-horizon prompt lab](long-horizon-prompt-lab/README.md) | Compare two task briefs and inspect what a reviewer can independently verify. | A stronger brief under the rubric can still fail in execution. |
| [Pairwise judge](llm-as-judge-skills/README.md#testing-the-judge) | Reverse the answer order and inspect how the implementation handles disagreement. | Use the offline test command for synthetic judgments. Live calls require provider access. |
| [Trace analysis](interleaved-thinking/README.md) | Locate an unsupported answer and propose a change to the prompt or tool. | A generated skill is a draft. Replay it on a second failure before adopting it. |
| [Book training pipeline](book-sft-pipeline/README.md) | Inspect a passage split and its rendering into a training pair. | The case study reports a single training run. Check for memorization on withheld work. |
| [Posts to book](x-to-book-system/README.md) | Trace a proposed chapter back to the source posts and identify where attribution can fail. | This is a design study. It includes no running collector. |

For a new example, name the input, the operation to observe and a plausible failure. Say which commands contact external services before asking a reader to run them. Link the complete skill directory for any procedure the example depends on.
