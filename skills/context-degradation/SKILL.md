---
name: context-degradation
description: "Diagnose and prevent recall failures in long contexts. Test instruction placement, lost-in-the-middle effects, distractions, stale assumptions and conflicting evidence on the same task."
---

# Trace a wrong answer back to its inputs

Pick the earliest wrong decision that affected the outcome. Identify the exact fact or rule that should have changed it and the source that establishes it. Pause work that depends on that decision. Preserve the failing trace and use redacted copies with recorded tool responses for replays.

## Did the fact reach the model?

Follow the source revision through retrieval, access filtering, summarization and final request assembly. Inspect the rendered input. A hit in a search log can disappear before the model sees it.

For a multi-step answer, identify each complete way to establish it. An approval may require the base policy and its exception, or a signed waiver. If the reader received only the policy and an expired waiver, neither route survived. Check the IDs of the passages in the final request. A correct guess can conceal the same loss as a wrong answer.

- If the fact disappeared, report the first stage where it was present on input and missing on output. Check whether exclusion was required by the reader's permissions.
- If the fact survived, try the same task with only the applicable instructions and verified evidence. If that also fails, check the task, model capability and grader.
- A shorter replay can succeed because it removed a competing claim, reduced length or moved a passage. Isolate the suspected cause before choosing a repair. If the actual request is missing, report which comparisons remain possible.

## Separate position from content

Keep the model, question, tool responses and grader fixed. Inspect each rendered variant and repeat the comparison on matched cases.

| Hypothesis | Change one feature | What would support it |
| --- | --- | --- |
| Position matters | Rotate independent, equal-length passages so the fact appears early, midway and late. | Errors follow position across different passage orders. |
| A distractor competes with the fact | Replace a plausible but irrelevant passage with neutral text of the same length. Keep the fact in place. | The wrong answer tracks the competing passage. |
| A task boundary was lost | Restore the missing boundary while retaining both tasks. | The answer stops applying the other task's constraints. |
| Two records apply to different cases | Restore their verified revision, account or date labels. | Both values are explainable and the agent selects the applicable one. |

[Lost in the Middle](https://aclanthology.org/2024.tacl-1.9/) found lower accuracy for middle positions in several retrieval settings. [Chroma](https://www.trychroma.com/research/context-rot) found that shuffling background sentences sometimes improved retrieval. Preserve chronology whenever it determines meaning. If the task requires connecting facts, include a [tracing or aggregation test](https://arxiv.org/abs/2404.06654) alongside lookup.

For a critical instruction, vary its placement only within the same authority level. Compare the rate of actual violations, including after a long tool result. Keep a required permission check in the tool or controller even if moving the instruction eliminates every observed miss.

## Contain an error that survives correction

Suppose a worker guesses that a release flag is enabled. A summary repeats the guess. The signed manifest says disabled and the release notes still say enabled. Removing the worker message alone leaves the same claim in the summary.

Reconstruct the session from before the guess. Restore verified later constraints, the applicable manifest and the correction. Exclude derived copies, including any that reload on restart. In an isolated replay, compare the suspect summary with one differing only in the disputed value. If the error follows that value, regenerate the affected notes and check the next session for recurrence. Leave the flag itself unchanged.

[Design a replay](references/patterns.md) with an unaffected control case. Revert the change if it breaks the control. Grade the answer, cited source and resulting state separately. The [offline comparison](scripts/degradation_detector.py) counts gains, regressions and missing observations per case. Run `python3 scripts/degradation_detector.py --help` for its paired JSONL format. Report the supported cause, a remaining alternative and which downstream artifacts still need verification.
