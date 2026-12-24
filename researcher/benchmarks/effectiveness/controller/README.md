# Can a worker build the controller?

We asked three fresh Codex workers to implement [the same policy](task.md). One saw no skills. One received the previous context-degradation and runtime-continuity directories. One received retrieval-diagnostics and mid-run-steering. They had the same frozen skill snapshots as the [decision trial](../../router/results-published/rc3.md). Each worker reported reading its assigned entrypoints and testing locally. Workers received no evaluator files or other workers' solutions. Access was restricted by instruction. No paid benchmark ran.

We fixed [ten variants of one dependency graph](cases.py) before requesting implementations. Each variant has nine jobs. A case passes only if every decision matches and the input is unchanged. The workers were asked for a pure Python function. After inspecting each implementation we ran it in an independent interpreter on each variant and recorded the [observations and implementation hashes](captures.json). Use the supplied records to replay grading. The implementations are untrusted trial submissions and are excluded from the collection.

| Assigned materials | Original key | Corrected key |
| --- | ---: | ---: |
| None | 7/10 | 10/10 |
| Previous pair | 7/10 | 10/10 |
| New pair | 7/10 | 10/10 |

The three mismatches per arm expose one error in the original key. In `withdrawal`, `combined` and `new_scope`, the submitted notification may already have been delivered. It needs reconciliation. Its downstream read `follow` was finished against a known obsolete revision. The task says known invalidation outranks uncertainty. The original key incorrectly assigned `hold` to that read. Every implementation returned `discard` while keeping the reconciliation open. The corrected key changes only that field on those variants. We preserved the original key so both comparisons can be reproduced.

Run `python3 researcher/benchmarks/effectiveness/controller/grade.py` from the repository root to compare both keys. A new submission must run outside the trusted evaluator. Pass a copy of each record from `cases()` to the submitted function in an isolated environment, compare input state before and after and save the returned map under the case name with the preservation flag. Never import a submitted implementation into the grader.

This small study tests one implementation per arm on one family, with a fairly explicit specification. It provides no estimate of transfer, effort saved or causal effect. The variants were unseen by workers in this exercise. They are now public regression cases. A stronger test should give the builder a real incident and a runtime interface, withhold the precise decision algorithm, vary the dependency graph, and grade effects in a disposable destination.
