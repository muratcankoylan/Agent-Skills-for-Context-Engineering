---
name: context-fundamentals
description: "Explain how context windows and attention affect recall, what an agent can see at each turn, and when to retrieve evidence on demand."
---

# What could the agent know at this turn?

Choose a question from the user's task and identify the evidence that would change the answer. Show how that evidence reaches the model. For a real run, use the request *after* retrieval, summarization and truncation. If the request is unavailable, label the reconstruction as hypothetical.

## Walk through a decision

Suppose a reviewer asks whether the next release will break an importer. The agent has read access to the repository.

| Visible in this request | Defensible conclusion | Missing evidence |
| --- | --- | --- |
| Schema paths and a file reader | The reviewer can request both versions. | The field definitions. |
| Candidate schema declares `order.id` an integer | The new contract requires an integer. | The released type and what the importer accepts. |
| Released schema requires a string, candidate requires an integer | The wire type changes. | Whether the importer accepts numbers. |
| The released importer rejects non-string IDs before conversion | This importer rejects a numeric ID. | Compatibility of any unexamined clients. |

Ask what a second worker could establish from the file paths alone. Unless the runtime forwards the excerpts, the worker needs its own authorized reads. If the importer lives in an inaccessible repository, leave its behavior unresolved and name the branch or test that would settle it.

## Explain what the window limit measures

The context window limits input length. A shared window must also accommodate the generated response. Instructions, tool schemas and result wrappers count too. A long tool response can push an earlier observation out of the next request. Check for that omission before explaining a miss in terms of attention.

Within one self-attention head, a query assigns relative weights to visible positions and combines their value vectors. The weights depend on the other positions the query can attend to. A document can survive truncation yet contribute little to a particular prediction. The U-shaped curve in [Lost in the Middle](https://aclanthology.org/2024.tacl-1.9/) plots task performance as evidence moves through the input. It measures answer accuracy. Inferring an individual head's weights from that curve would require evidence the experiment did not collect.

Keep the two definitions together when comparing them. Start with an index for the wider repository and fetch only the affected importers. Selective reads can save space but may miss a dependency or cost an extra turn. [Li et al.](https://arxiv.org/abs/2407.16833) compare those choices across QA tasks.

For a live walkthrough, [trace each component](references/context-components.md) from its source into the request. For an offline demonstration, run `python3 scripts/context_manager.py` from this directory. The [preview](scripts/context_manager.py) lists omitted documents using a rough character estimate. Use the deployed tokenizer on the serialized request for an actual budget.
