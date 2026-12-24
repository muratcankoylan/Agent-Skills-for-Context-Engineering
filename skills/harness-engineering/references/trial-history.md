# What a controller must remember between trials

Suppose a research agent proposes dropping articles with the same title before fetching them. The objective is to save retrieval work while keeping every distinct correction to a source. A prior filter already collapses identical revisions of the same publication. Decide whether the new filter deserves a trial and whether the result can be trusted after a restart.

## Admit the idea before spending on it

Record the trigger, current action, proposed action, affected consumer, evidence and failure to prevent. Check both past adoptions and rejected attempts. Compare what the filters *do* on the same records.

| Input | Existing revision filter | Proposed title filter |
| --- | --- | --- |
| Same publication and revision repeated | Fetch once | Fetch once if titles match |
| Correction with the old title | Keep the new revision | Risks losing the correction |
| Two publications with the same headline | Keep both | Risks dropping one |

A title match alone cannot justify dropping a record under this objective. Keep the counterexample with the rejection. A proposal to group likely duplicates for review is a different action with a different risk. A new title for the same deletion rule adds no evidence. If fields needed to distinguish revisions are missing, record the uncertainty and retain the candidate source.

For a source-backed instruction, preserve the retrieved revision and passage that supports the proposed change. Separate discovery metadata from inspected evidence. A failed download leaves the claim unverified. Refresh the source when its version changes or an assumption expires. Preserve the earlier snapshot when authorized so the old trial remains interpretable.

## Make the result independently decidable

For a revised grouping rule, freeze a manifest including repeated revisions, corrections, missing IDs and distinct publications with matching headlines. Supply a known failing filter and the unchanged parent to the same evaluator. Reject an evaluator that accepts the known loss or cannot account for the parent. Keep a separate set of unseen cases outside the worker's feedback.

Record all expected and observed IDs with multiplicity. Count retrieval work for every attempt including retries. Apply the preservation rule before considering savings. If the output is prose, bind each required judgment to a named criterion, its evidence and the designated reviewer. A critical failure survives a favorable average.

| Observation | Controller decision |
| --- | --- |
| The correction is absent from a complete output | Reject the candidate. Save the missing ID and reproducer. |
| The evaluator lost a record or the input revision changed | Mark the comparison invalid. Repair the test separately and run both sides again. |
| The candidate keeps every required revision but the cost difference is within repeat variation | Retain the parent. Repeat only if better evidence could change the decision. |
| All required checks pass and the agreed saving is reproduced on fresh cases | Submit the tested revision and evidence for review. |

## Replay a disputed result

For a small fixture, let the input be publication A at revision 1 twice (A1), A at revision 2 once (A2) and B at revision 1 once (B1). Give them all the same headline. A complete trace needs four input dispositions, including the duplicate, and three distinct source revisions available for review. Count both facts. A single fetched page cannot establish that the correction survived.

If a worker reports three downloads, inspect which records they contain. Fetching A1 twice and B1 once has the expected count but misses A2. Test this candidate against the evaluator before trusting the price comparison. A timeout on A2 is a recorded failure, while the absence of its disposition indicates a broken trial record.

## Keep enough state to resume

Store the immutable plan, append-only attempt events and checked artifacts separately. The controller owns the transition history. A worker may submit observations. Give the monitor read access to the minimum records it needs. A plain file with one writer can suffice for a local run. Concurrent updates need a store that can reject a stale owner and commit a transition once.

The following is an illustrative event sequence. Identifiers refer to immutable records in the controller's store.

```jsonl
{"trial":"T4","event":"reserved","plan":"P4","attempt":1,"lease":"L2","reservation":"R4"}
{"trial":"T4","event":"frozen","attempt":1,"parent":"A","candidate":"B","manifest":"M4","evaluator":"E3"}
{"trial":"T4","event":"scored","attempt":1,"results":"O4","charges":"C4","failed_case":"correction"}
{"trial":"T4","event":"rejected","attempt":1,"reason":"lost revision","case":"correction","active":"A"}
```

Stop the process after each line in separate trials. Reconstruct the next step from durable evidence.

1. **Reserved only.** Look up the original job and any charges before reissuing it. Fence an expired owner. Keep the reservation until the provider accounts for the attempt.
2. **Frozen without a score.** Recover the named inputs. If a result already exists, verify its origin and completeness. A retry gets a new attempt number, its own charge and the same comparison inputs.
3. **Scored without a decision.** Verify the evidence against the manifest and evaluator. Apply the rule once using the trial, attempt and expected state. A repeated notification must return the same decision.
4. **Rejected.** Verify A remains active. Reconcile children, costs and unused reservations. Prevent a late success from reopening T4.

For a reviewable result, the handoff includes the diff, parent, candidate, resource use, changed and unchanged outcomes, unresolved risks and exact action awaiting approval. Inspect the destination after an ambiguous publication. Recheck the active base before acting on an old approval.

Suppose a new controller sees approval for B on base A, but the destination has advanced to C. Inspect the recorded operation and the destination revision history. If B already landed and C followed it, record the prior success and leave C in place. If C arrived first, create a new candidate against C and repeat the affected checks. If the order cannot be determined, preserve the uncertainty and stop publication.

A status report should cite the last verified event, current active revision, outstanding jobs and spend, last source refresh, next owner and blocker. If the worker claims adoption but the log ends at scoring, report the discrepancy. A monitor cannot promote the candidate by describing it as active.
