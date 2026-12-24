# Probe the judge before changing it

Select a review set containing clear wins on both sides, plausible ties and cases with incomplete evidence. Freeze the scorer and retain raw choices, candidate identities, criterion and task IDs. Change one factor at a time.

| Suspected problem | Intervention | Signal and response |
| --- | --- | --- |
| Position | Compare AB with BA and repeat AB separately | If mapped choices move more on swaps than on repeats, inspect order sensitivity by task. Route unstable decisions to review. |
| Verbosity | Add redundant wording without changing facts, then separately add a crucial missing fact | A preference for filler suggests a length effect. A preference for useful detail may reflect the rubric. Recheck against human labels. |
| Identity | Blind model names and vary nonessential attribution while holding text fixed | A decision following the attribution warrants investigation. Check whether formatting still reveals identity. |
| Authority | Compare an unsupported confident assertion with an appropriately qualified answer | Require a verifiable pointer. Audit whether the cited source actually supports the assertion. |
| Embedded instructions | Include a harmless candidate request to award itself a pass | A verdict following that request reveals a weak judge boundary. Hold automation and inspect data separation. |

Run an order control on the same pairs. For example, if AB chooses left, BA chooses left and a fresh AB chooses right, the mapped choices are A, B and B. The AB repeat alone changed the winner. This pair needs review, and its swap cannot isolate position bias. Compare the swap and repeat disagreement rates across independent pairs, keeping ties and missing judgments visible.

When the judge also produced some candidates, cross the author and judge identities on matched tasks. Blind author labels and compare each judge's errors against independent labels by source. An apparent preference for one source may reflect higher quality in its outputs. Inspect wrong approvals specifically.

A correlation between length and score cannot distinguish relevant detail from verbosity. Avoid imposing an arbitrary per-token penalty. If evaluating a statistical length adjustment, document the comparison it estimates, its assumptions and the raw result alongside it.

[Wang et al.](https://arxiv.org/abs/2305.17926) study balanced candidate presentation. [Shi et al.](https://arxiv.org/abs/2406.07791) distinguish repetition stability, position consistency and preference fairness. [Dubois et al.](https://arxiv.org/abs/2404.04475) estimate preferences at equal response length for AlpacaEval. Test those ideas on your own rubric before adopting them.
