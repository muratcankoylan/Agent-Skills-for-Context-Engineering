# Reproduce a context failure

## Freeze a case

Choose a question with an independently checkable answer. Preserve a redacted, scoped copy of the actual request after any truncation. Pin retrieved content and tool results so that a changing document cannot masquerade as a context effect. Record any redaction that removes potentially relevant evidence. Keep an original failing trace separate from replays.

An example case for a release audit follows.

```yaml
case: flag-state
question: Is the feature enabled for the release candidate?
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

## Trace downstream effects

For the flag example, removing `obs-a` while leaving `note-b` still exposes the original assertion. Exclude both from the active request and inspect all outputs that consumed either. Preserve the audit record. A cleared prompt cannot undo a message already sent or a setting already changed. Verify state independently and obtain any required authorization before corrective actions.

## Decide whether to resume

Resume affected work only when the required evidence is present, the contradiction has been resolved for the applicable revision, and the next operation is known to be safe. Continue unrelated work with the known-good state where possible. Report missing evidence or irreconcilable sources explicitly.
