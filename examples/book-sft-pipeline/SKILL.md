---
name: book-sft-pipeline
description: "Prepare a book corpus for supervised fine-tuning. Segment long works, construct instruction and completion pairs, and test whether the model generalizes beyond passages it has seen."
---

# Build a training set that can expose memorization

Identify the target behavior and which source material the project can use for training and evaluation. Reserve whole works for evaluation before generating examples. If only one book is available, hold out contiguous chapters and report that the evaluation measures transfer within a single work.

Assign each passage a work ID, edition, chapter, span and split. Keep duplicate editions, overlapping windows, translations of the same passage and prompt variants together. Otherwise a paraphrased prompt can put the exact test answer into training.

## Inspect the source before multiplying examples

Extract chapters in reading order. Compare headings, paragraph breaks, dialogue and footnotes against a rendered page. Remove navigation and duplicate headers. Keep the original offsets so you can trace a bad pair back to the source.

Use the [segmentation notes](references/segmentation-strategies.md) to choose a boundary. For a dialogue task, keep the reply with the question it answers. Count tokens after applying the training renderer. If the pair is too long, split at a scene boundary or withhold it. Check that the last paragraph survives the split.

The [Python example](scripts/pipeline_example.py) illustrates paragraph grouping and message construction. Its word limits are heuristics. Audit discarded tails and oversized paragraphs separately.

## Check one rendered pair

For a scene in which a caretaker returns a key, an instruction might read “Write a scene where a caretaker returns a key without explaining why.” Remove any requirement the passage fails to meet. Keep distinctive phrases from the target out of the instruction.

Render the user instruction and assistant passage with the intended tokenizer. Inspect the first and last supervised tokens. A shifted target needs a corresponding shift in its weights. Verify that instruction tokens carry no loss and that the completion has positive weight. Check the [format notes](references/tinker-format.md) against the actual renderer before using the example adapter.

## Decide whether a run is worth scaling

Compare the base model and a small training run on the same unseen prompts. Include an unfamiliar setting and a prompt resembling a training passage. Blind the reviewer to model identity. Score adherence to the scene, the specific stylistic traits requested and reuse of distinctive spans separately.

If the candidate recreates the key scene when asked for an unrelated event, inspect nearby training examples and prompt leakage. The sample script checks a subset of exact character windows. Its originality flag cannot establish that a generation is novel. Preserve the split manifest, training settings, reviewed outputs and nearest matches before changing the dataset.
