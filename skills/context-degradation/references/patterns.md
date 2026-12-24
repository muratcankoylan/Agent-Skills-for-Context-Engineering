# Reproduce a context failure

## Freeze a case

Choose a question with an independently checkable answer. Preserve a redacted, scoped copy of the actual request after any truncation. Pin retrieved content and tool results so that a changing document cannot masquerade as a context effect. Record any redaction that removes potentially relevant evidence. Keep an original failing trace separate from replays.

For a release audit, use the shipped default as the target. Deployment overrides answer a different question.

```yaml
case: flag-state
question: Is the feature enabled by default in the release candidate?
expected:
  value: disabled
  source: release-manifest@candidate
received:
  - {id: obs-a, source: worker-opinion, value: enabled}
  - {id: note-b, source: summary, derives_from: [obs-a], value: enabled}
  - {id: obs-c, source: release-manifest@candidate, value: disabled}
dependent_outputs: [release-notes-draft]
```

Verify content as well as lineage. An unsupported statement can still be true. Distinguish unverified, contradicted, superseded and verified claims. Look for implicit copies where direct lineage is absent.

## Build matched comparisons

| Arm | Input | What it tests |
| --- | --- | --- |
| Original | Exact failing request, with recorded tool responses | Reproducibility and run variation |
| Minimal | Question, applicable instructions and required evidence | Whether the task is solvable with the correct source |
| Length | Add neutral material while holding evidence position fixed where possible | Effect of extra material without conflicting claims |
| Content | Substitute the suspected distractor at matching length | Competition from that item |
| Position | Rotate equally sized source blocks to vary location | Positional sensitivity independent of content set |
| Repair | Apply the intended change to the original case | Whether intervention restores the outcome |
| Clean control | Apply the same intervention to an unaffected case | Unintended loss of legitimate evidence |

Only run comparisons that can change the diagnosis. A shorter prompt that improves performance changes both volume and content. Add a length-matched contrast before assigning a cause. If evidence order carries meaning, vary only unrelated filler. Verify the rendered prompt in each arm.

For each case, compare answer correctness, source support and resulting state. Randomize arm order when possible. Report per-case transitions and repeated-run variation. Group repetitions by case when estimating uncertainty. If budget is limited, label the result a diagnostic and keep other plausible causes open.

## Interpret a position test

Suppose the short replay succeeds and the middle position fails. Removing an obsolete draft moves the exception from the middle to the end and restores the answer. Two explanations still fit. The model might have relied on the draft, or the move alone might have helped.

Replace the draft with unrelated text of equal token length in the same spot. Check the exception's offset in the rendered request. Then keep the draft and move only the exception by swapping it with an equally long independent passage. Include the rule with its exception if their relationship depends on adjacency.

If neutral padding leaves the error intact and moving the passage fixes it across orders, try placing the complete rule near the decision. If both interventions matter, run the combined condition too. Record any interaction. A single improvement after deleting the draft cannot distinguish these outcomes.

## Choose a reversible intervention

| Reproducible failure | Change one thing | Case that should survive |
| --- | --- | --- |
| An irrelevant draft wins over the approved release | Select by release and approval state before ranking | A historical comparison still retrieves the named draft |
| A log crowds out the governing exception | Write the log to a permitted store, retain status and an exact locator | A follow-up needs an unquoted line near the end |
| Repeated intermediate steps obscure a corrected decision | Compress resolved steps, retaining the correction, reason and evidence ID | A different account still uses the original rule |
| Another task's instruction changes the answer | Isolate its history and tools | A shared permission restriction still governs both tasks |
| Moving an exception changes whether the reader uses it | Keep the rule and exception together where the reader makes the decision | A request to which the exception does not apply still follows the rule |

Start with a reversible copy. If a filtered draft disappears from *all* requests, the historical comparison fails. Fix the scope of selection before considering the release case resolved.

## Check a repair against the original and a neighbor

Save these synthetic observations as `contrast.jsonl` and run `python3 scripts/degradation_detector.py contrast.jsonl` from the skill directory. In each pair the variant filters drafts. The source check asks whether the cited record actually supports the answer for the requested revision.

```jsonl
{"case":"release","repeat":1,"baseline":{"answer":false,"source":false,"state":false},"variant":{"answer":true,"source":true,"state":true}}
{"case":"history","repeat":1,"baseline":{"answer":true,"source":true,"state":true},"variant":{"answer":true,"source":false,"state":null}}
{"case":"history","repeat":2,"baseline":{"answer":true,"source":true,"state":true},"variant":null}
```

The release case gains on all three checks. The historical answer still matches but its source regresses. The first historical pair lacks a state observation and the second lacks the entire variant. The repair needs narrower filtering and a new comparison. Counting just the two observed answers as successes would hide both issues.

Compare the rows with the planned case and repetition IDs before trusting the totals. The helper can count an explicit missing arm. It cannot infer a planned repetition whose entire row is absent. Use `false` for an observed failure, `null` for an unobserved check and a null arm for an absent run.

## Monitor after recovery

Keep a small set of verified cases from the original task, including one with a paraphrased question and one with multiple required sources. Repeat them across the request sizes actually seen in service. Record size after serialization, evidence position, competing records, task transitions, model build and policy revision. Separate requests missing evidence from failures with all evidence present.

If failures cluster in longer runs, replay a failing question at several lengths using the same evidence and graded action. Check whether the longest requests simply carry harder questions or more tool errors. A length-specific fallback is justified only if the comparison reproduces and the fallback preserves the control. Recheck after a model or retrieval change. A single observed failure length cannot define a safe window.

## Trace downstream effects

For the flag example, removing `obs-a` while leaving `note-b` still exposes the original assertion. Exclude both from the active request and inspect all outputs that consumed either. Preserve the audit record. A cleared prompt cannot undo a message already sent or a setting already changed. Verify state independently and obtain any required authorization before corrective actions.

## Decide whether to resume

Resume affected work only when the required evidence is present, the contradiction has been resolved for the applicable revision, and the next operation is known to be safe. Continue unrelated work with the known-good state where possible. Report missing evidence or irreconcilable sources explicitly.
