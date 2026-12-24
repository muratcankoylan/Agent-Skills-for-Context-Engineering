---
name: context-fundamentals
description: "Explain how context windows and attention affect recall, what an agent can see at each turn, and when to retrieve evidence on demand."
---

# Reconstruct what an agent could know

Choose a decision from the user's task. Name the observation that would change the answer, then locate that observation in the request the model received. Work from the rendered input after retrieval, summarization and truncation. Label a reconstructed request as an estimate and identify any missing trace.

## Follow one observation through a tool call

A reviewer asks whether changing `order.id` breaks a released importer. The agent can read the repository. At each turn, distinguish what it can establish now from what it could look up next.

| Evidence visible so far | Defensible conclusion | Next check |
| --- | --- | --- |
| A file reader and two schema paths | Both versions can be requested. | Read the definitions at pinned revisions. |
| The candidate requires integer IDs. | The new contract requires an integer. | What did the release require? |
| The release requires strings. | The wire type changes. | Does the released importer accept numeric IDs? |
| The importer rejects non-string JSON IDs, except on a partner feed. | A numeric ID fails on the general JSON path. | Which path receives the changed producer's output? |

The model selects a tool from its description. The runtime authorizes and performs the read. Only the part of the result included in a later request can support the model's next decision. Compare the [rule with and without its exception](references/context-components.md#preserve-the-scope-of-an-excerpt). If the route is unknown, give the conditional answer and name the configuration or test that would settle it.

Repeat the exercise for a second worker. An inherited path gives it a place to look. It needs the actual excerpt or its own permitted read. Track provenance too. An importer comment about a planned migration documents intent. A prior worker's claim that it shipped needs verification. The user's request for a review still limits the scope of work.

## Check capacity before diagnosing recall

Count the serialized messages, tool definitions, call arguments, results and wrappers once. Reserve space for generation if the window is shared. The input must satisfy both the provider's input cap and the remaining shared space. Cached tokens still occupy that space.

A long result may evict an earlier observation. Compare the final input with the [source inventory](references/context-components.md#map-each-source) before attributing a miss to attention. For a local demonstration, run `python3 scripts/context_manager.py` from this directory. The [preview](scripts/context_manager.py) uses a rough character estimate and lists omissions. Use the deployed tokenizer and actual request format for a real budget.

If the evidence survived, test two questions separately. Can the agent recover each type? Can it connect both types to the importer and choose the right route? The largest accepted request sets a capacity limit. The lengths at which either task succeeds reliably depend on the model, question and surrounding material.

In a self-attention head, the query at a position assigns relative weights to the keys it can attend to, then combines their value vectors. Other visible tokens affect those weights. [Lost in the Middle](https://aclanthology.org/2024.tacl-1.9/) measured answer accuracy as evidence moved through the input. A performance curve alone cannot tell you the weights of an individual head.

## Choose what to load

Keep the two definitions and their governing conditions together for the comparison. Use an index to find affected importers, then fetch the relevant paths. That saves space when only a few paths matter. It adds a turn and can miss a dependency if the index lacks a recognizable entry. [Li et al.](https://arxiv.org/abs/2407.16833) compare retrieval and long inputs across QA tasks.

Conclude with the decision the visible evidence supports, its scope, and the smallest additional read that could change it. For the partner path, accepting an integer establishes only that it passes this validation step. Preserving an identifier such as `"007"` through a numeric conversion is a separate compatibility question.
