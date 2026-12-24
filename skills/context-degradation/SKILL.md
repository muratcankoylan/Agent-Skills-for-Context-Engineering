---
name: context-degradation
description: "Diagnose and prevent recall failures in long contexts. Test instruction placement, lost-in-the-middle effects, distractions, stale assumptions and conflicting evidence on the same task."
---

# Diagnose a context failure

Find the first wrong decision that affected the result. Pause dependent work, preserve the trace and identify the fact or instruction that should have changed the decision. Reproduce the problem on an isolated copy with recorded tool responses. Keep track of anything redaction removes.

## Establish whether the answer was available

List the complete ways to support the decision. An approval might require a policy **and** its exception, or a valid signed waiver. A policy plus an expired waiver leaves the question unresolved, even if the agent guessed the right answer.

Follow each source revision through access filtering, retrieval, packing, summarization and the rendered request. Check the actual text. A passage ID can survive after the relevant line was cut.

- **No complete route survived.** Locate the first transition that lost the last sufficient route. Distinguish required access restrictions from accidental omissions. If a stage was never logged, identify the interval in which the loss could have occurred.
- **The evidence arrived.** Replay the same question with just the applicable instructions and verified evidence. If it still fails, inspect ambiguity, model capability, tool behavior and the grader.
- **Only the short replay works.** It changed length, position and competing content together. Identify which change matters before prescribing a remedy.

## Separate position from content

Keep the model, question, tools and grader fixed. Verify each rendered variant and repeat on matched cases. Start with the comparison that could change the proposed fix.

| Suspected cause | Intervention | Supporting observation |
| --- | --- | --- |
| Evidence position | Rotate independent equal-length passages through early, middle and late positions. | Errors follow position across orders. |
| Competing claim | Replace a plausible distractor with neutral material of equal length. Keep the fact in place. | The error follows the distractor. |
| Cross-task interference | Restore a missing task boundary while keeping both tasks visible. | The agent stops applying one task's constraints to the other. |
| Conflicting scopes | Restore verified account, revision or date labels. | The agent can explain both values and select the applicable one. |

[Lost in the Middle](https://aclanthology.org/2024.tacl-1.9/) found lower accuracy at middle positions in several retrieval settings. [Chroma](https://www.trychroma.com/research/context-rot) found that shuffling background sentences sometimes improved retrieval. Preserve chronological order where it carries meaning. Include a [tracing or aggregation task](https://arxiv.org/abs/2404.06654) when success requires combining facts.

For critical instructions, vary placement within the same authority level. Measure violations after long tool results. Keep permission checks in the tool or controller regardless of observed compliance.

## Repair the affected decision

A release manifest says a flag defaults to disabled. A worker says it is enabled. A generated summary repeats the worker's claim. First pin the question. For a running deployment, inspect effective configuration and overrides. For the shipped default, verify the manifest. Preserve equally authoritative disagreements over the same revision until independent evidence resolves them.

If a bad guess persisted through a summary, record the rejected source and replay from before the guess. Restore verified later corrections and compare two summaries differing only in the disputed value. If the error follows that value, regenerate dependent notes, inspect the release draft and check what reloads on restart. Leave the actual flag unchanged.

Use the [repair comparisons](references/patterns.md#choose-a-reversible-intervention) to test the smallest reversible change. A filter that hides drafts must still allow a historical draft lookup. A fresh task context must carry shared restrictions. Test each remedy on the failure and an unaffected case that depends on the material at risk.

Grade the answer, supporting source and resulting state separately. The [offline comparison](scripts/degradation_detector.py) counts paired gains, regressions and missing observations. Run `python3 scripts/degradation_detector.py --help` for the [replay format](references/patterns.md#check-a-repair-against-the-original-and-a-neighbor). Report the supported cause, remaining alternatives and unverified effects. Roll back a repair that breaks the control.
