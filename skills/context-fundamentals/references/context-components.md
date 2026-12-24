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

## Reveal information as the question narrows

- **Discovery.** The repository index reveals that schema definitions and importer tests exist. It does not establish compatibility.
- **Selection.** Reading both definitions reveals the changed type. Preserve any conditions, migration notes or version gates governing those fields. If splitting a long document, retain section identity and verify that no boundary or oversized paragraph disappears.
- **Verification.** Read the importer or run a permitted fixture. Name the tested version, input and result. If only a subset was checked, state its scope.
- **Continuation.** A short note can retain the finding, evidence pointers and untested clients. Keep its provenance as a generated note. Restore original instructions from the runtime and preserve valid tool-call pairs. Never represent a generated summary as a system instruction.

## Explain the trade-off

A small targeted request that lacks the old definition cannot answer the review question. Loading every importer log may add noise and still miss the same definition. A useful contrast is a request containing both schema excerpts and the relevant importer branch. Compare what each request can establish before predicting what a model will actually infer.

If size matters, count the serialized input with the deployed tokenizer, including wrappers and tool schemas. Reserve the output allowance where the window is shared. Record estimates separately from provider measurements. Cached input can still occupy context.
