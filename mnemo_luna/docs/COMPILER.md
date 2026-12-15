# Parallel extraction and memory compilation

Use `configs/compiler.json` with a **fresh store**. Its defaults select the experimental version. The strict configuration remains available in `configs/openrouter.json`. Existing ready sessions retain their extraction identity. Import original dialogue into another store when changing writer settings.

## How a session sees earlier context

Call `Memory.add_many(sessions, user_id, workers=8)` with ordered rows containing `session_id`, `reported_at` and `messages`. Python validates the order and stores the original turns before dispatching writers. Each worker receives the full current session. It may also see earlier raw turns chosen independently of writer completion order.

| Setting | Context alongside the current session |
|---|---|
| `history="off"` | None |
| `history="previous"` | The immediately preceding eligible session |
| `history="retrieve"` | Up to `history_k` earlier turns, five by default, selected using the current session as the query |

A known current date excludes earlier rows with unknown or later report dates. If the current date is unknown, the supplied order governs. All eligible turns belong to the same user. A question's `as_of` cutoff filters reports before ranking. With embeddings enabled, the writer selector combines sparse ranks and cosine ranks using reciprocal rank fusion. It uses the mean of current turn vectors. No generated summaries or previous completions enter writer prompts.

**Example.** If a user says “I extended it to 20 minutes” after a session on a Redis cache, Luna may refer to the earlier source to explain “it”. The update still needs evidence in the new session. The earlier statement keeps its original report date. An ambiguous reference can remain unresolved. Two records with similar names never create a replacement by themselves.

## What each switch does

- `span_sources` gives each original text segment a stable ID. Luna selects IDs. Python copies the original characters. `historical_span_ids` are checked against the earlier selection and kept separately from the current evidence. The writer schema is available from `mnemo_luna.recovery.span_schema()`.
- `partial_validation` validates components, removes unattested aliases, rejects broken or circular dependencies and checks the remaining records with the strict validator. A summary that could repeat rejected facts is discarded. The stored `recovery` field reports `full`, `partial` or `raw` and the reason codes. An unparseable response retains the original dialogue and a failure record. Exact citations establish provenance only.
- `lexical` keeps exact word matches, adds a second English suffix-normalized score and reduces the influence of frequent speaker prefixes and function words. Numerical and negation cues remain available. For hybrid search the dense side is unchanged.
- `compiler` adds retrieval views for trigger conditions, preserves explicit correction links and shows potentially comparable reports sharing a subject label, predicate and explicit scope. Compatible time quantities can be compared in seconds. It reuses redundant raw or exchange positions for other matching evidence. Both older and newer sources remain available. The resulting groups do not declare which state is correct.
- `structured_brief` separates direct support, related evidence, conflicting reports and missing information. Python validates source membership per claim. The distiller can optionally identify two retrieved fact IDs for elapsed days, order, overlap, containment or age. Python calculates the result, preserves uncertainty and appends cited results to the reader. A birth date must be explicit and the event must share the same local subject for age. February 29 birthdays use March 1 in non-leap years.
- `refocus` repeats the current question after the evidence. `normalize_citations` accepts commas, semicolons and source ID labels with exact membership checks. `direct_on_invalid_brief` discards an invalid JSON, citation or calculation plan and uses the already scheduled reader on retrieved evidence. This path is marked `invalid_brief_direct`. Transport and incomplete generation errors remain visible.

## Expected calls

There is at most one extraction generation per new session. Retrieval and compilation use no generative model. Answering uses a reader alone or one distillation plus one reader. Embeddings and benchmark grading are separate. A missing source can still cause an unsupported answer, a valid source can support the wrong claim, and a calendar operation can use the wrong pair of events. Inspect the traces and run the [paired live test](../ASTRA_START_HERE.md).

```bash
python -m mnemo_luna --config configs/compiler.json demo --offline
python -m mnemo_luna --config configs/compiler.json ingest --sessions examples/sessions.json --user demo --workers 4
python -m mnemo_luna --config configs/compiler.json ask --user demo --question "How many notebooks did Joo buy, and when?"
```

Only the first command runs without network access. Keep exports, messages, SQLite files and private evaluation outputs out of Git.
