# Trace the request that mattered

Start with a question whose answer changes if a particular piece of evidence is missing. For a schema review, ask whether switching the type of `order.id` breaks the released importer.

## Map each source

| Component | What to inspect | What can go wrong |
| --- | --- | --- |
| Instructions | Current request, applicable rules and later corrections | The summary repeats an earlier scope |
| Tool definitions | Effective inputs, permissions, errors and result limits | A search tool returns names while the model expects contents |
| Retrieved document | Revision, section, neighboring qualifications | The current schema replaces the released baseline |
| History | Which decisions, questions and verified observations survive | A previous inference is presented as a source |
| Tool result | Request ID, status, payload and omissions | A complete-looking excerpt was truncated |

A useful identifier includes the source, version and local section. For example, `release-v1/schema.json#order.id` and `candidate/schema.json#order.id` make a comparison possible. A floating path can resolve to different bytes tomorrow.

## Account for a shared window

Suppose a request has an 8,000-token shared window, a 7,500-token input limit and a 1,200-token output allowance. The binding input limit is 6,800. If the serialized request already takes 6,100 tokens and the next result adds a 60-token wrapper, the payload has 640 tokens available. A cached instruction block still contributes to the 6,100. With separate input and output windows, the same input limit would leave 1,340 tokens for the payload.

Measure the final serialization again after inserting the excerpt. Escaping, tool arguments and boundary tokens can change the count. Check the output cap separately. If the rule fits only without the exception, narrow the surrounding history or fetch the feed-specific rule intact before deciding.

## Decide what belongs in the initial request

Keep the goal, governing constraints and evidence needed on every path visible. For optional material, ask how a reader would recognize the need to open it, resolve a stable identifier and verify completeness. An index entry called `notes-17` gives little reason to read it. `Importer exceptions by input format, release v1` gives a reader a question it can answer.

For instructions, supply the invariant and a discriminating example. “Check compatibility” leaves the evidence standard open. “Search for the string `isinstance`” assumes one implementation. Try “Compare what the producer emits with what the released consumer accepts. Show one input that distinguishes them, or name the missing contract.” Test on an importer that validates elsewhere and a tolerant one that converts numbers.

For tools, expose enough of the contract to choose a call before retrieving details. A catalog listing `read_schema` should distinguish the candidate from a named release and explain whether the response is a complete document or a page. A response covering only the first page cannot establish that a field is absent.

## Preserve the scope of an excerpt

Imagine that the released importer has the following rule.

```text
JSON input
  Reject non-string identifiers.
  Exception for the partner feed
    Convert integers to strings before validation.
CSV input
  Parse all identifiers as text.
```

The fragment “Reject non-string identifiers” looks decisive for an integer. With only that line the reader cannot tell which feed it governs. Carry the ancestor heading and the exception with the rule, or return an explicit continuation for missing qualifiers. Ask which feed the changed producer uses. General JSON fails on an integer, partner JSON converts it and CSV exercises a different parser. A test of the partner feed cannot establish compatibility of the general one.

When dividing a document, retain revision, section path, source range and any governing headings. For a table keep units and column names with the row. Split oversized sections into addressable ranges and check for gaps from the first to the last range. A reader seeing overlapping chunks should be able to identify repeated lines from the same source.

## Reveal information as the question narrows

- **Discovery.** The repository index reveals that schema definitions and importer tests exist. It does not establish compatibility.
- **Selection.** Reading both definitions reveals the changed type. Preserve any conditions, migration notes or version gates governing those fields. If splitting a long document, retain section identity and verify that no boundary or oversized paragraph disappears.
- **Verification.** Read the importer or run a permitted fixture. Name the tested version, input and result. If only a subset was checked, state its scope.
- **Continuation.** A short note can retain the finding, evidence pointers and untested clients. Keep its provenance as a generated note. Restore original instructions from the runtime and preserve valid tool-call pairs. Never represent a generated summary as a system instruction.

## Explain the trade-off

A small targeted request that lacks the old definition cannot answer the review question. Loading every importer log may add noise and still miss the same definition. A useful contrast is a request containing both schema excerpts and the relevant importer branch. Compare what each request can establish before predicting what a model will actually infer.

If size matters, count the serialized input with the deployed tokenizer, including wrappers and tool schemas. Reserve the output allowance where the window is shared. Record estimates separately from provider measurements. Cached input can still occupy context.

## Show what an omission changes

Run this synthetic example from the skill directory. The first build fits the task, source and qualifier. The second still fits the task and source but omits the qualifier.

```python
from scripts.context_manager import ContextBuilder

preview = ContextBuilder()
preview.add_section("task", "Check partner ID.")
preview.add_section("rule", "JSON needs text.", required=True)
preview.add_section("exception", "Partner converts integers.")
preview.build(max_tokens=20)
assert preview.get_usage_report()["omitted"] == []
preview.build(max_tokens=10)
assert preview.get_usage_report()["omitted"] == ["exception"]

preview.add_section("exception", "Partner converts integers.", required=True)
try:
    preview.build(max_tokens=10)
except ValueError as error:
    assert "exception" in str(error)
else:
    raise AssertionError("the builder lost a required qualifier")
```

The shorter request loses the governing exception. Marking it required makes the same build fail visibly. In a real request, free space by dropping unrelated material or verify the feed separately. The example packs plain text by a character estimate. Its concatenated output has no message roles or tool-call structure and should stay a teaching aid.
