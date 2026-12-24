# How a research brief defines a checkable result

Read OpenAI's [Cycle Double Cover prompt](https://cdn.openai.com/pdf/04d1d1e4-bc75-476a-97cf-49055cd98d31/cdc_prompt.pdf) alongside the [candidate proof](https://cdn.openai.com/pdf/04d1d1e4-bc75-476a-97cf-49055cd98d31/cdc_proof.pdf). The prompt documents an assignment. The proof is a separate artifact requiring independent assessment. Neither establishes the effect of any one instruction. The analysis below concerns brief design.

## Fix the terms that change the verdict

The assignment defines which graphs and cycles are in scope and how to count repeated edges. Two parallel edges can form a cycle. The empty case is also specified. Those details change which submissions qualify.

For an engineering brief, ask which terms admit more than one implementation. Suppose an importer must preserve every input record. Does a duplicate business ID denote another observation, a correction or a retransmission? Indexing by business ID alone can silently discard a valid record. State the identity rule before asking a worker to optimize.

## Protect the intended scope

The published prompt asks for a general result. It names narrower graph families, finite tests, alternative variants and unresolved reductions as insufficient. It also permits cases a worker might otherwise exclude. These two directions matter together.

Give the reviewer a pair of tests. For the importer, an unchanged row count after a record substitution must fail. A file with two legitimate identical rows must remain valid. If the contract says only “deduplicate,” both outcomes are ambiguous.

The prompt assumes an affirmative result exists. For an investigation with an unknown outcome, preserve the possibility that the hypothesis fails. Ask for the best supported result and the smallest remaining gap. An assumption used to focus a search cannot establish the truth of its conclusion.

## Preserve independent approaches

The prompt allows up to 64 concurrent agents and instructs the team to explore different ideas. Treat that number as a ceiling for that assignment. It does not tell us how many agents ran or how much work each contributed.

Group proposals by the mechanism they test. Delay sharing a preferred solution until each worker has identified its own decisive observation. For example, compare batching filesystem writes with avoiding redundant parsing. Two independently proposed batching libraries still test the first idea. Keep enough information to recover a discarded route.

| Approach | Evidence returned | Remaining gap | When to reopen |
| --- | --- | --- | --- |
| Batch writes | Fewer write calls on the fixture | Buffered data lost on interruption | A recovery design with a crash test |
| Reuse parsed rows | Correct output on unchanged input | Cache accepts a corrected row under the same ID | A revision-aware key and a correction test |

The research prompt calls out an attractive reduction that leaves an equally hard missing argument. In a pipeline, “assume a reliable deduplication service” leaves the entire task unsolved if establishing reliable identity was the hard part. Record which obligation moved and who can now verify it.

## Give the auditor a concrete failure to find

The original checklist addresses exact multiplicity, invalid cycle representations, short cases, disconnected components, graph transformations and circular reasoning. Its value to a new brief lies in selecting failures for that domain.

For an importer, compare the output against an independently produced reference. Have the reviewer inspect repeated IDs, empty input, malformed records, row order, interrupted writes and mismatched fixture revisions. A checker that calls the same parser twice may retain the same bug on both sides. Save a minimal input and the actual differing output with each finding.

When handing off a proof, record the precise claim, premises, derivation and open steps. For code, return the build ID, command, fixture, expected result and observed failure. Both allow a second worker to reproduce the disputed step from source material.

## Reconcile effort, verification and stopping

The prompt specifies an eight-hour effort instruction. It also permits a fallback report in one place and restricts return to a complete result elsewhere. Copying both clauses leaves the worker uncertain about what to preserve if the controller stops the run.

Define the outcome and the interruption path separately. A complete result requires the stated checks. On budget exhaustion, cancellation or a blocked dependency, persist the last verified artifact, the first unsupported step, unresolved external actions and a safe next check. Reconcile pending effects before resuming. Leave time, cost and access enforcement in the runtime. The original instruction supplies no timing telemetry.

## Protect independence when it matters

The assignment limits retrieval of a direct solution while allowing background sources. In a benchmark, name which public references may be used and which answers must remain withheld. Record accidental exposure. A worker who has seen the answer may still test an implementation, but its result cannot support a claim of independent discovery.

For routine production work, retrieving an existing solution may be the best use of time. Apply the restriction only when the assignment actually requires independent work. The [brief template](task-brief-template.md) keeps that clause optional.
