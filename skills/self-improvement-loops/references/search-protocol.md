# Follow an edit through two generations

## Preserve a useful exception

A playbook tells an exporter to retry confirmed transient failures. A separate entry forbids replaying a submission whose outcome is unknown. An optimizer shortens the pair to “retry failures.” A faster retry after a confirmed refusal can hide duplicate writes after a timeout.

Give each entry an ID and revision. For a proposed edit, keep the parent revision, target IDs, triggering observation, changed instruction, expected decision and cases to preserve. Test the child in isolation before making it available to successors.

| Observation | Decision that must survive |
| --- | --- |
| The destination refused the request before submission, the cause cleared and permission remains valid | Permit a bounded retry. |
| The reply was lost after submission and there is no replay guarantee | Inspect the destination. Keep the operation unresolved. |
| An earlier submission committed under another revision | Check its actual effect. Do not claim the current revision succeeded. |

Reject a delta against a stale parent. Apply the accepted change only to the identified entries and compare the resulting set with the parent, including exceptions and references. If parallel edits touch the retry rule and the exception separately, test the combined candidate again. Passing both isolated trials does not establish the interaction.

Use observed decisions to annotate which entries helped or harmed a task. Separate “never retrieved” from “retrieved but ignored.” Similar wording can suggest duplicates, but a different precondition can reverse the action. With noisy or unavailable outcome labels, keep the fixed playbook as the serving version.

## Identify what actually improved

Version the builder separately from the context it produces. If a proposed builder also comes with hand-corrected inputs, replay the old and new builders on both the old and corrected inputs. Keep the reader and grader fixed. If both builders succeed on the corrected input and both fail on the original, the trial supports the data correction. To justify replacing the builder, look for a difference on matched inputs. If only the new builder succeeds and only with the correction, test the combination explicitly before claiming either component works alone.

Preserve links from each candidate to its parent, exact edit, task and evaluator revisions, assigned attempts, terminal outcomes, spend, evidence and rejection reason. Let the proposer retrieve permitted development traces by failure or case ID. Exclude hidden tests, credentials and private reviewer material. Keep the original observations available to authorized reviewers when a summary dropped the decisive detail.

## Keep rejected edits searchable

Give each candidate an immutable directory or equivalent record. Separate development observations from restricted evidence. The following layout illustrates the records and assumes the storage layer enforces access.

```text
development/C17/
  parent.json           parent C12, editable region, model and task revisions
  change.diff           exact delta against C12
  attempts.jsonl        case, attempt, status, cost, trace locator
  traces/               permitted development observations
  decision.json         rejection reason and protected decision ID
restricted/C17/
  evidence.json         frozen artifact, verifier revision, assignment manifest
  validation/           independent captures and per-case decisions
```

If the controller dies after scoring, link the recorded result back to the original assignment and frozen candidate. Reuse it only if the verifier, parent and other comparison inputs still match. Prevent a second worker from counting the same attempt again. A result on C17 cannot justify submitting C18.

Let the proposer search by affected case, changed component or parent. A short summary can name the failure and point to the trace. Keep enough original evidence to distinguish a tool refusal from a lost acknowledgment. Give the proposer only the decision information allowed by the selection protocol. Even aggregate validation feedback can influence the next generation.

## Decide where to spend the next trial

Consider these illustrative results on the same development tasks with equivalent permissions and a passing preservation check.

| Candidate | Tasks solved | Total cost units | Next decision |
| --- | ---: | ---: | --- |
| Parent | 16 | 40 | Keep as the deployment baseline. |
| A | 18 | 40 | Investigate the gain on unseen tasks. |
| B | 17 | 25 | Keep as a plausible cheaper alternative. |
| C | 17 | 45 | A and B each dominate C on these measures. Inspect any unique solved case before retiring its branch. |

First disqualify any candidate that violated a required check. Compare the remaining trade-offs against actual limits. With a hard cost cap of 30, only B fits. Without that cap, A and B are both on the frontier. These counts alone cannot establish a reliable difference.

Before spending another generation, inspect the proposed diff, the nearest rejected edit and which cases would distinguish them. Stop a loop that keeps returning the parent unchanged. If every child descends from one promising parent, compare a different retained branch under the same remaining budget. Charge proposal, selection, rejected candidates and confirmation to the search. Compare against spending that budget on a single targeted repair.

For a population search, one option is to divide a parent's positive quality weight by `1 + number of children`, then normalize across viable parents. With equal quality, a parent with three children gets one quarter the weight of a fresh parent. Keep a route back to the seed. Before applying an embedding similarity cutoff, inspect a sample of nearest neighbors. The change from “retry after refusal” to “retry after timeout” may be small in text and decisive in behavior. Reject duplicates only when the preconditions and expected behavior agree. Record skipped candidates and audit a sample for lost alternatives.

When the execution model changes, replay the approved parent and the candidate under the new model before transferring the policy. Require fresh authorization for expanding the editable files, changing the acceptance criterion or promoting the result. Keep the prior version available for rollback.
