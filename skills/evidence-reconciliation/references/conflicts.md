# Build and test an evidence table

Use a table only if a reader needs to inspect several comparisons. For a single mismatch, an inline source and qualification may suffice. Keep the table as data outside any automatically loaded instruction path.

## Example with shared origins

A team asks whether a new retrieval policy improved the fraction of questions answered correctly on the release test set. The following sources are fictional.

| Observation | Original record | Scope | Relationship |
| --- | --- | --- | --- |
| Baseline answered 72 of 100 correctly | run A, results row 4 | release set, all questions | baseline |
| Candidate answered 68 of 80 correctly | run B, rows 4 and 5 | release set, attempted questions only | 20 abstentions omitted |
| Two worker summaries call the candidate better | run B, row 4 via the same dashboard | attempted questions only | both derive from B |
| Candidate answered 81 of 100 correctly | run C, row 4 | development set | different test set |

Read the evaluation policy before converting. If abstentions count as incorrect and run B covers the same 100 questions, the candidate answers 68 of 100 correctly against 72 for the baseline. If those missing questions were never evaluated, the complete-set result is unknown. The two summaries add no independent observations. The development result answers a different question. None of these counts establishes a statistically reliable difference.

Check the effect of uncertainty before requesting more data. On attempted questions B scored 68/80, or 85%. With 20 documented abstentions scored as failures, its full-set score is 68%. If instead the logs for those 20 questions are missing, and each can contribute at most one success, the full-set score lies between 68% and 88%. These bounds describe missing information. Estimating sampling uncertainty is a separate question.

Compare those bounds with the decision. A claim that B beats A's 72% must wait. At least five of the missing questions would need to be successes to establish a higher observed score. A requirement to exceed 90% already fails under the best possible completion. These conclusions assume the same 100 assigned IDs and scoring policy.

If two independent measurements concern the same stochastic quantity, keep their sample sizes and uncertainty. Do not silently average estimates with different sampling procedures or collapse genuine variation into a contradiction. For an inference, retain the inputs, transformation and assumptions so another reviewer can reproduce it.

## Distinguish a contradiction from a change in what was measured

A dashboard says a run processed 90 items. The export lists 94 successful attempts. Before picking a figure, reconstruct the unit of account. Four retries might describe work already represented in the dashboard.

1. Pin the run, cutoff and inclusion rule. Request the original rows with stable item IDs, attempt IDs and terminal state. Check whether both sources include late arrivals.
2. Reconcile identities. If four attempts repeat existing items and the distinct sets agree, report 90 items and 94 successful attempts. Counting attempts is appropriate for a billing question only if that is the billing unit.
3. If four distinct items appear only in the export, check the dashboard refresh time and filters. An older cutoff can explain the discrepancy without showing which population the user intended.
4. If both sides claim the same snapshot and definition, retain the unmatched IDs and the conflicting records. Do not average the totals. A downstream action requiring a complete manifest must wait. A decision that only requires evidence of one specific successful item can proceed if that item is independently verified.

Report which branch the observations support. If all you have are the two totals, the retry explanation is a hypothesis. Give the owner the exact comparison needed to settle it.

## Checks that can change the answer

- Reverse report order, add a mirror and rename the worker. The supported result and number of original observations should remain stable.
- Remove the record explaining the missing questions. The candidate's full-set result should become unresolved.
- Ask about the development set. The relevant record should change to C.
- Add an authenticated correction to B and a later repost of the obsolete original. Verify that the correction governs only the affected scope.
- Introduce conflicting measurements with the same revision, population and metric. Verify that the answer preserves the disagreement and asks for the missing run conditions.

Score the selected observation IDs, scope, applied conversion and decision independently. Check source entailment against the actual passages. Also include clear cases so an agent cannot pass by always abstaining.

## Evidence and limits

[Jin et al.](https://aclanthology.org/2024.lrec-main.1466/) study how repeated evidence affects retrieval-augmented models. [Tan et al.](https://arxiv.org/abs/2401.11911) examine conflicts between generated and retrieved contexts. [Cattan et al.](https://arxiv.org/abs/2506.08500) annotate conflict types and desired responses in search. These studies motivate the tests. The table and checks above are engineering proposals for agent reports.
