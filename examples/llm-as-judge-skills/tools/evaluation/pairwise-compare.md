# Compare two responses

Use `executePairwiseCompare` or `EvaluatorAgent.compare` for a preference such as clarity. Verify factual and operational requirements independently. A preferred answer can still fail a required check.

The [implementation and schemas](../../src/tools/evaluation/pairwise-compare.ts) accept `responseA`, `responseB`, `prompt`, a nonempty list of distinct criterion names and optional `context`. Both `allowTie` and `swapPositions` default to true. Setting `allowTie` to false rejects ties at any level. Setting `swapPositions` to false requests one judgment and omits `positionConsistency`.

## Read the result

Check `success` before consuming a verdict. The previous example returned a tie with reduced confidence when passes disagreed. Callers that assumed every result had a winner must handle two unresolved outcomes.

| Status | Success | Meaning |
| --- | --- | --- |
| `judged` | true | A valid single pass, or agreement on the overall result and every criterion across both orders. `winner` is A, B or TIE. |
| `review` | false | Both passes are valid but disagree. Inspect `positionConsistency` and `passes` before deciding. |
| `invalid` | false | Invalid input, a failed call or malformed judgment. Check the request and the number of valid passes before repeating a call. |

Both unresolved outcomes have null `winner`, `confidence` and `analysis` and an empty summary comparison. The `passes` array retains valid evidence even when the second call fails. Treat it as potentially sensitive.

## Reconcile display order

A and B in structured output identify the original candidates. In the BA pass the first slot contains the original B. The tool maps the overall winner, criterion winners, assessments and analysis back to their original owners. It matches rows by the requested criterion name. Duplicate, absent or extra rows invalidate the pass. Narrative text is preserved verbatim. Read references to display slots in that text using each pass's `order`.

| Display choice in AB | Display choice in BA | Result if all criteria agree |
| --- | --- | --- |
| First | Second | A |
| Second | First | B |
| First | First | Review |
| Tie | First | Review |
| Tie | Tie | TIE |

`positionConsistency.disputedCriteria` lists criterion disagreements even if both judges chose the same overall winner. For a resolved comparison, top-level assessments and analysis come from the first pass. `confidence` is the model's self-report or the rounded mean of both self-reports. Calibrate it against held-out human judgments before using a threshold. Swapping order alone cannot distinguish position sensitivity from sampling noise.

Run `npm test -- tests/pairwise-offline.test.ts --retry=0` in this example directory for [mocked cases](../../tests/pairwise-offline.test.ts). The other test files can make paid calls.
