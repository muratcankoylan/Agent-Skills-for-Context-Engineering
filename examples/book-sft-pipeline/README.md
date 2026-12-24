# Prepare a book for supervised fine-tuning

Use the [standalone skill](SKILL.md) to split a work, inspect the resulting training pairs and test for memorization. The [worked example](examples/gertrude-stein/README.md) includes sample outputs and configuration. Reserve the evaluation material before generating variants of a passage.

## Installation

This example is separate from the plugin. Read the instructions in place or copy the whole example into an unused skill directory. For Codex, run this from the repository root.

```sh
mkdir -p .agents/skills &&
  test ! -e .agents/skills/book-sft-pipeline &&
  test ! -L .agents/skills/book-sft-pipeline &&
  cp -R examples/book-sft-pipeline .agents/skills/
```

See the [installation guide](../../INSTALL.md) for other hosts. The sample pipeline illustrates formatting. Check the actual training renderer, source permissions and provider costs before starting a run.

## What's Included

```
book-sft-pipeline/
├── README.md                 # This file
├── SKILL.md                  # Complete skill documentation (standalone)
├── examples/
│   └── gertrude-stein/       # Complete case study with real outputs
│       ├── README.md         # Results and analysis
│       ├── sample_outputs.md # Raw model outputs
│       ├── training_config.json
│       ├── dataset_sample.jsonl
│       └── pangram/          # AI detector screenshots
├── scripts/
│   └── pipeline_example.py   # Conceptual implementation
└── references/
    ├── segmentation-strategies.md
    ├── tinker-format.md
    └── tinker.txt
```

## Key Results

Trained Qwen3-8B-Base on Gertrude Stein's "Three Lives" (1909):

| Metric | Value |
|--------|-------|
| Training examples | 592 |
| Loss reduction | 97% |
| Pangram AI detector | 70% Human |
| Training time | 15 minutes |
| Total cost | $2 |

## Related Context Engineering Skills

This skill applies patterns from the [Agent Skills for Context Engineering](../../README.md) collection:

| Skill | Application |
|-------|-------------|
| [project-development](../../skills/project-development/) | Staged pipeline architecture |
| [context-compression](../../skills/context-compression/) | Segmentation strategy |
| [multi-agent-patterns](../../skills/multi-agent-patterns/) | Orchestrator pattern |
| [evaluation](../../skills/evaluation/) | Modern scenario testing |
| [context-fundamentals](../../skills/context-fundamentals/) | Prompt diversity |

## Resources

- [Dataset on Hugging Face](https://huggingface.co/datasets/MuratcanKoylan/gertrude-stein-style-sft)
- [Research Paper](https://arxiv.org/pdf/2510.13939) (Chakrabarty et al. 2025)

## License

MIT

