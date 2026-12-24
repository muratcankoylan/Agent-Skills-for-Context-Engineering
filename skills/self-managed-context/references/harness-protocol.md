# Harness Protocol Reference

These notes cover the released Context Language Models code at [commit 18dc111](https://github.com/facebookresearch/context-language-models/tree/18dc11115f50f261233c5bba7937834491e307e8) (checked 2026-12-24), licensed CC BY-NC 4.0, plus the paper's Appendix E where a protocol is described but not shipped. Prompt wording below is paraphrased with attribution. Defaults are pinned to that commit and are volatile (claim-self-managed-context-harness-defaults).

**Scope.** These are reproduction notes for the research implementation. Its permissive role conversion, prefix protection and rollback behavior assume the experiment's message format. For a deployed system use the stricter transaction in the skill entrypoint. Keep every trusted instruction and outstanding action in runtime-owned records, preserve tool pairings and treat edits as untrusted data. The runtime must bound time and spend independently of edit accounting.

For implementation details see [Mirror File](#mirror-file), [Parse-Back Rules](#parse-back-rules), [Edit Gate](#edit-gate), [Receipts](#receipts) and [Budget Controller Defaults](#budget-controller-defaults). For experiments see [Skill Evolution Loop](#skill-evolution-loop), [RL Advantage](#rl-advantage) and [Suffix Cache Reuse Configuration](#suffix-cache-reuse-configuration).

## Test a deployment before enabling writes

This exercise uses a stricter controller than the research implementation below. Begin with a read-only replay. Give the worker a copy of settled turns and capture the proposed operation, the request the runtime would build and the next action. Never mutate the original conversation during this test.

Take a completed lookup L1 and its result, a pending write W2 and a later user correction U3. Pin W2 and U3 outside the editable view. A successful replacement of L1 keeps the source IDs, preserves the adjustment in U3 and leaves W2 pending. Run each variation from the same initial state.

| Variation | Observation at the controller |
| --- | --- |
| Render and parse without altering text | Same roles, order, provenance, tool associations and visible content. Stop if the round trip alone changes a decision. |
| Replace just the result, leaving a live tool call without its partner | Reject the proposal. Rebuild a complete exchange or replace the entire settled unit. |
| A permitted note contains text resembling a turn header | Keep the text within the note or reject the edit. No new role appears in the model request. |
| Another worker advances the base before publication | Reject the stale proposal. Refresh the view before selecting a replacement. |
| Permission to read L1 expires before publication | Discard the draft, re-filter the live view and rebuild derived notes. Restoring an earlier mirror may expose data again. |
| Replacement fits by itself, but the serialized receipt pushes the request over budget | Refuse publication. Return a bounded status through the controller and retry only with a smaller legal request. |

For each proposal, log the base and committed revisions, affected event IDs, policy, before and after token counts, first changed position, outcome and remaining limits. Store content only where authorized. Count no-op edits, failed edits and recovery calls in elapsed time and spend even when task-step accounting exempts them. A repeated no-op with the same base and requested change is a reason to refresh or fall back.

Before switching to live edits, replay a second turn that needs a detail removed from L1. Verify a permitted read can recover the original and that a revoked read cannot. Force a restart after accepting an edit but before the worker receives its receipt. A repeated proposal must resolve to the recorded revision or a conflict. Reapplying a patch blindly can duplicate a note or erase later work.

### Check restart behavior with one committed edit

For a deployment test, bind each proposed operation to the worker, base revision, affected event IDs and exact replacement. Use a disposable event store and drop the first acknowledgement after commit.

| Attempt | State on receipt | Required behavior |
| --- | --- | --- |
| Worker submits edit E for L1 at r12 | Base current, permission valid | Publish r13 once with E's outcome |
| Worker retries E unchanged | r13 already committed | Resolve the existing outcome without inserting a second copy |
| Worker reuses E for different content | r13 already committed | Reject the identity conflict |
| A user correction advances the view before an unchanged retry | Current view r14 | Preserve r14. Report the original outcome only within current access rights and refresh the mirror |
| Worker proposes a different edit based on r12 | Current view r14 | Reject the stale base and require a fresh proposal |

This test covers publication of a view. An external operation mentioned in that view needs an independent check against its destination.

## Mirror File

The reference implementation refreshes one file per agent context under `/tmp/.live_ctx/` before each command. It excludes the protected prefix, initially the system prompt and initial task (`protect=2`). The first rollback extends protection to include the ledger.

Each turn starts with a header on its own line. For example, a worker inspecting a CSV parser might see this pair.

```text
[[CTX_TURN 1 role=assistant]]
grep -n "split(',')" src/parser.py

[[CTX_TURN 2 role=tool]]
142:    fields = line.split(',')
```

Turn numbers start at 1 within the editable region. The parser ignores them, so use separate stable IDs in a deployment. Tool calls render as `name {json-args}` text. The reference treats whitespace-only differences as no change. Verify any task where whitespace affects code or exact evidence.

## Parse-Back Rules

The reference parser `parse_back(edited, protected)` reconstructs the experimental message format as follows.

1. Re-pin the protected prefix from the original messages, never from the file.
2. Surviving headers define the remaining turns. Text before the first header, or a file with no headers, becomes a user turn.
3. Only `assistant` keeps its role. Every other role, including `system`, `tool` and invented roles such as `notes`, becomes `user`. Tool-call structure is lost.
4. Drop turns whose body is empty (emptying a turn deletes it) and merge consecutive same-role turns.

This conversion loses tool-call pairing and can make generated text look like a user request. Reproducing that behavior in a controlled experiment provides no authority guarantees. In a system with privileged actions, preserve original roles and identifiers out of band. Reject forged roles, stale revisions and orphaned tool calls before publishing the new view.

## Edit Gate

Measure growth against the round-tripped original (`parse_back(rendered)`) to exclude parse normalization. In the reference, `fit` allows growth within the budget and refuses growth if no budget is configured. This default can be changed through an environment variable or agent keyword argument. The `shrink` policy rejects any growth. Rejection leaves the view unchanged.

The research gate can accept an edit that reduces the view but leaves it over budget. A deployed controller still needs to check that the complete next request fits before sending it.

## Receipts

The reference appends a receipt when the mirror changes or the command text mentions its file or directory. Otherwise it omits the receipt.

| Situation | Receipt content |
| --- | --- |
| Edit applied, did not grow, within the limit | Applied, tokens before and after, turn count |
| Edit applied but still over the limit | Applied, still over, compact more now or the session ends |
| Edit applied and grew (fits) | Applied, grew. Warns of possible duplication |
| Edit rejected by gate | Rejected, the rule in force, sizes |
| Command referenced the file but exited non-zero | No change, the exit code |
| Command referenced the file but matched nothing | No change, a reminder of the real header format |

With a budget, every result includes a readout like `[context: ~N/LIMIT tokens]`. The strict target LIMIT equals the budget minus reserve. An `OVER` marker appears when the calibrated count exceeds it.

## Free Edit Turns

A turn is free (does not consume task-step budget) only when the edit was applied, the command printed nothing to stdout or stderr, and it exited 0. Any output, non-zero exit, or no-match edit costs a normal turn.

## System Prompt Content (paraphrased)

The reference prompt prioritizes task success and states the budget. It places no penalty on extra turns. A usage readout follows each result. The prompt asks the model to work directly on the refreshed file, locate text with code, preserve surviving headers and replace settled sections with specific notes. A worked example identifies a turn by matching its header. Printing the entire file would duplicate material already in context.

The prompt also asks the model to batch edits. Rewriting a small early section under a long useful tail forces that tail through prefill again. When an edit is necessary, leave enough detail in the replacement to continue without repeating the original work.

Tool outputs longer than the observation cap are head- and tail-truncated (5,000 characters each in the reference config) with a hint to produce less output.

## Budget Controller Defaults

| Setting | Default | Purpose |
| --- | --- | --- |
| Reserve | 2,048 tokens | Strict target is budget minus reserve |
| Protected prefix | 2 messages | Rollback and parse never touch system and task |
| Tokenizer | Local o200k count times a calibration ratio | Local estimate calibrated to the served tokenizer |
| Calibration filter | Ignore ratios outside [0.5, 3.0] | An outlier can indicate a truncated or cached prompt or a gateway miscount |
| Nudge tiers | 25%, 50%, 75% of the budget | Each fires once and re-arms below its threshold |
| Adaptive urgent band | Enabled by default. Use max(10% of limit, 2x largest of the last 3 tool outputs), capped at 50% of limit | Warns every turn inside the band. A larger unseen output can still overflow |
| Retry on limit | Up to 50 rollbacks per run at the agent level (the standalone controller defaults to 0, meaning final turn then stop) | Overflow becomes a recoverable event instead of the end of the run |
| Rollback margin | 2,048 tokens | Free just enough room for one compaction |
| Rollback escalation | The first four consecutive rollbacks without an applied edit free one margin. From the fifth, depth grows by one margin per rollback, capped at max(three quarters of the target, margin) | Breaks livelock without discarding more than necessary |
| Newest-output cap | Head and tail truncate only the newest tool output to fit | Keeps older turns intact |

The experiments used different retry limits. BrowseComp-Plus allowed up to six rollbacks and EdgeBench-10 up to 50. TerminalBench 2.1, skill evolution and steering ended the run on overflow.

The reference changes its message as pressure rises.

| Message | Requested behavior |
| --- | --- |
| Low, at or below 25% | Report size and track attempted queries. Omit the compaction recipe to limit premature deletion. |
| Middle, through 50% | Finish the current unit and consolidate once. |
| High, above 50% | Compact settled spans. The prompt warns that retaining under a quarter of a touched region often leads to repeated work. |
| Urgent | Compact on this turn. Crossing the limit leaves one final turn. |

The middle and high messages request a note preserving rejected candidates with reasons and a “do not retry” marker, exact queries and commands, verified and unverified values, and the next action.

After overflow the notice identifies lost turns, remaining room and the commands responsible for the oversized output. It suggests repeating them with less output. Only an applied edit resets escalation. In a deployment check the effects of each command before any retry. Restoring the view cannot reverse an external write. Once the budget and retries are exhausted, the reference grants one final turn to submit the answer before grading.

## Skill Evolution Loop

The released code (`clm_icl`) runs the incumbent on training tasks. Each round builds a note from up to five pairs of traces by default. It prioritizes the same task with different rewards, then worst and best runs across tasks, then successful attempts on one task at different costs. A proposer reads the note and writes complete candidate skills. The loop discards malformed candidates.

For each valid candidate, compute development accuracy minus incumbent accuracy (`d`) and the paired standard error of task differences (`SE`). The code uses an unpaired combination when task sets differ.

| Development comparison | Decision in the released loop |
| --- | --- |
| `d > SE` | Pass |
| `d < -SE` | Fail |
| Within one standard error | Pass only for lower cost measured in the same units |

Choose the highest accuracy among passing variants, breaking ties within one standard error by cost. Without a development split the loop logs a warning and selects on training tasks. Treat this as in-sample selection. The one-standard-error rule governs search. It cannot establish generalization after repeated selection.

Appendix E describes a separate procedure. Four parallel proposers each read at least ten rollouts and write at least four rewrites predicting effects on accuracy and cost. A lineage stops after five consecutive proposals without development improvement. Each candidate gets six training instances and, if at least as accurate as the frontier, twelve more. Only the development split of 102 instances per task with one seed determines frontier membership and selection. After freezing the archive, evaluate once on 102 held-out instances with three seeds.

## RL Advantage

Stepwise GRPO splits trajectories at context edits. Each segment trains on the exact input that produced it. The same outcome advantage applies to every segment, with no differentiation through edits.

```text
A[i, t] = r_i + w_eff * a_eff_i * m_i[t]
a_eff_i = clip((mean_cost_successes - cost_i) / mean_cost_successes, -1, 1)   for successful i
a_eff_i = 0                                                                     for failures, or groups with < 2 successes
m_i[t]  = 1 on context-edit tokens, 0 elsewhere
w_eff   = 0.25
cost    = prefix-reuse FLOPs of the trajectory
```

For a synthetic check, suppose two successes cost 60 and 100 units. The mean successful cost is 80. The respective efficiency terms before weighting are +0.25 and −0.25. A cheaper failed attempt gets zero. With only one success in the group the efficiency term vanishes for everyone. Check the mask separately on ordinary answer tokens.

The reference trained Qwen3.5-9B on 3,040 OpenResearcher prompts for 70 steps with 8 prompts and 32 rollouts per prompt per step. It used a 28K budget, a 2,048-token reserve and up to 80 turns excluding editing turns. GPT-5.4-nano supplied binary rewards under the DeepSearchQA rubric. The CLM run also penalized failed tool calls and malformed outputs. Table 2's summary harness trained on task reward alone (claim-self-managed-context-rl).

## Suffix Cache Reuse Configuration

The reference patches SGLang 0.5.16 at startup without changing source files.

- In full-attention layers, compare the new prompt with the previous one. Relocate up to K surviving spans, largest first. Re-rotate key positions, splice after the edit and prefill new tokens. Keep moved entries in session-private slots outside the shared radix tree. Fall back to normal prefill if allocation fails.
- On hybrid models, linear-attention layers restore recurrent state from the end of the previous prompt at the first relocated span. Full-attention layers reflect the edit. Recurrent states are saved only at cached request boundaries, so divergence inside a span can shorten the prefix hit even under standard caching.
- Defaults are K = 6, linear-attention mode `fork`, recomputation of each block's last 16 tokens and 12 side sessions of 30,000 tokens each. The separate side buffer occupies about 22 GiB for Qwen3.6-27B at these defaults. Lower the static memory fraction to make room and provision sessions for concurrent conversations.

Relocated state can retain dependencies on earlier text. Compare against fresh prefill on corrections. When read authority changes, rebuild from authorized material before resuming.

## Prefix-Reuse FLOPs

Count forward compute for prompt tokens after the reusable prefix and decode for generated tokens. Sum over the trajectory to include repeated prefill. This is a theoretical estimate under standard serving. Measure GPU time separately. The suffix cache experiment reports empirical token reuse (claim-self-managed-context-edit-cost, claim-self-managed-context-scr-savings).
