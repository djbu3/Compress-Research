# Mnemo Luna 0.3.0

## Start with LoCoMo

[Use the new configuration](configs/compiler.json) · [See the results](docs/LOCOMO_RESULTS.md) · [Run the paired evaluation](ASTRA_START_HERE.md) · [How the switches work](docs/COMPILER.md)

This version adds parallel extraction with optional earlier dialogue, exact source spans,
partial validation, revised keyword ranking and source-linked evidence compilation.
The source comparison includes all ten LoCoMo conversations. At equal source counts
across four settings, complete annotated evidence rose from 1,027 to 1,130 of
1,533 scorable questions. Revised keyword ranking accounts for the measured gain.
Live answer accuracy remains unmeasured.

```bash
python -m pip install -e .
python -m unittest discover -s tests -q
python -m mnemo_luna --config configs/compiler.json demo --offline
```

The new pipeline is opt-in. Use a fresh database for the new writer. The examples
below that use `configs/openrouter.json` describe the older strict controls.

## Package overview

A runnable, single-process conversation-memory package with **GPT-6 Luna extraction
and optional GPT-6 Luna distillation through OpenRouter**, followed by a
**GPT-4o-mini answer**.

This folder implements the memory changes discussed after the Gemma research:
source-linked facts, entities and events, explicit status and quantities, separate
report/event dates, retrieval of supporting dialogue, and readable grouped evidence.
It generates no automatic `previously → now` update cards.

The package is a separate implementation with the familiar `Memory.add()`,
`search()`, `build_context()` and `answer()` workflow. The full internal mnemo checkout
was unavailable here, so this is **not a bit-exact fork or a drop-in replacement for
its configuration and return schemas**. Existing research folders are preserved.
No live API validation or benchmark improvement is claimed by the code tests.

## Source-grounded statement update

Version 0.2.0 adds **speech acts, sourced conditions/scope/attribution, and required
interpretation context** to the existing extraction response. For example:

> Assistant: You could use PostgreSQL.  
> User: Only for the analytics service.  
> User: If the migration passes, use that.

The memory retains a conditional request about one service, the original suggestion
that explains “that,” and the user as the source of the request. Python checks exact
quotations, recovers these source turns, and renders the annotations. It does not
decide that the migration passed or make PostgreSQL a global preference.

No generation stage is added. Existing temporal normalization, event status,
quantities, local identities and explicit correction links remain available.
The new fields do not change retrieval search text or ranking. Their cited sources
are recovered when a selected fact needs them, even outside adjacent turns.
Both the direct reader and the optional distillation path retain the qualifications.
Old records with no new fields remain usable and show `speech_act=unknown`.

Set `"statement_annotations": false` to hide the new labels while retaining source
recovery. `ask` and `context` also accept `--no-statement-annotations`. This switch
supports a matched-evidence comparison; it does not restore an old extraction model.
For schema details and the limits of semantic validation, see
[STATEMENT_SCHEMA.md](docs/STATEMENT_SCHEMA.md).

The new paired test is described in [PAIRED_EVALUATION.md](docs/PAIRED_EVALUATION.md).
It holds extracted memories, retrieved sources, reader settings and questions fixed,
then compares evidence with and without the annotation labels. It measures a
presentation intervention on the same memories, not a whole-system win over canonical
mnemo. Software checks and a synthetic live panel do not establish LME/BEAM gains.

The extraction prompt/schema identity changed. Read existing stores normally, but
use a separate database when re-extracting an old session under the new version.

## Start here

From this folder, with Python 3.10 or newer:

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
python -m mnemo_luna demo --offline
```

The offline demo uses an invented conversation and a fixed extraction fixture. It
prints the resulting evidence document; it does not call Luna or GPT-4o mini and is
not a model-quality result.

The client automatically reads your existing saved key at
`~/.config/openrouter/api_key`. A process-level `OPENROUTER_API_KEY` takes priority.
For a different saved-key location, set `OPENROUTER_API_KEY_FILE` to its path. The
package does not require another key prompt, the Codex launcher, or a dotenv loader.

Check configuration and key availability, then make a small real-model check:

```bash
python -m mnemo_luna --config configs/openrouter.json doctor
python -m mnemo_luna --config configs/openrouter.json doctor --live
python -m mnemo_luna --config configs/openrouter.json demo --live
```

`doctor` without `--live` sends no network request. The live doctor makes a synthetic
JSON-readiness request to the extractor and reader. Add
`--roles extractor distiller reader` to check all three roles separately. The live
demo exercises extraction, retrieval, configured distillation and answering on the
invented example, using an in-memory database rather than your stored conversations.

**Place `--config` before the subcommand**, as in the commands above.

## Which models run, and how many calls?

The supplied [configuration](configs/openrouter.json) uses:

| Stage | Model or operation | Generative requests |
|---|---|---:|
| Add one new session | `openai/gpt-6-luna` via OpenRouter | 1 |
| Validate/store facts and times | Local Python and SQLite | 0 |
| Retrieve and assemble evidence | BM25 + dense embeddings + source recovery | 0 |
| Optional query-specific brief | `openai/gpt-6-luna` via OpenRouter | 1 |
| Final answer | `openai/gpt-4o-mini` via OpenRouter | 1 |

Embedding requests are network requests but are not generative LLM calls. They have
separate receipts and counters. Retrieval uses the original question; it does not
call an LLM to decompose the question, classify it, rerank results, or verify each item.

`configs/openrouter.json` enables distillation because the requested setup specifies
Luna for both extraction and distillation. Thus a new session costs one extraction
generation, and an answered question normally uses two generations: Luna brief,
then GPT-4o mini. Extraction is not repeated for each question.

To use the previously discussed **one-answer-call** design:

```bash
python -m mnemo_luna --config configs/openrouter.json ask \
  --user joo --question "How many notebooks did I buy?" --no-distill
```

Alternatively set `"use_distill": false` in your local configuration. The bare Python
`Config()` default is also `False`; the supplied JSON explicitly overrides it.

Re-ingesting an identical session is idempotent and makes zero extraction requests.
If retrieval finds no source material, the package returns an insufficient-information
answer without a reader request. Otherwise, every stage makes at most one
application-initiated HTTP request: there are no SDK retries, JSON-repair calls,
automatic fallback models, or retry loops. A failed stage stops visibly. Provider
internal execution is outside this application's call counter.

## Multilingual temporal programs (v2)

Luna now emits a canonical temporal gloss and typed operation alongside the literal
source expression in the existing extraction call. Python computes dates and
intervals; vague times, duration, ordering and recurrence remain symbolic when
appropriate. Within-session event anchors are recovered with their source evidence.
The final reader receives the computed annotations even after distillation.
See [TEMPORAL_PROGRAMS.md](docs/TEMPORAL_PROGRAMS.md) for operation examples,
limitations, compatibility and validation status.

## What changed in memory construction

| Previous failure risk | Behavior in this package |
|---|---|
| Unrelated facts in one category become an update chain | No category-based supersession or generated update cards |
| Fact subject confused with the person speaking | Subject/entity references are separate from source speaker and role |
| Similar sentences counted as one event | IDs identify source occurrences; no fuzzy text deduplication |
| Plans treated as completed changes | Status and explicit negation remain visible |
| Report date treated as event date | Two fields, with event-time precision and ambiguity preserved |
| Relative time taken from an old quotation | Required anchor choice; uncertain/historical anchors stay unresolved |
| One record assumed to contribute one unit | Explicit quantities and units; no automatic record-count arithmetic |
| Missing source citation replaced by first turn | Unknown IDs and nonliteral quotes fail validation |
| Extraction misses a detail or fails | Original source turns remain stored and retrievable |

The extractor emits concise supported claims and explicit relations. It does not
store a speculative chain of thought. A sourced `corrects` relation retains both
versions and their evidence; it does not automatically delete or mark the older
version as false. Entities and event IDs are scoped to their session, so a shared
name is not silently treated as global identity.

See [the schema and temporal rules](docs/SCHEMA.md) for the complete fields and
examples. Exact quotation validates source linkage, not whether a paraphrase or
relation is semantically correct. The model can still extract something incorrectly.

## How retrieval is organized for GPT-4o mini

The original question searches atomic claims, search hints, session summaries, raw
turns and adjacent exchanges. Sparse and dense ranks are combined by reciprocal
rank fusion. A fact and its search-hint view share a canonical identity rather than
becoming two independent facts.

The selected items recover their cited original turns, nearby turns in the same
session, and explicitly related local facts. Correction relationships and event
peers retain their supporting sources. Expansion is recorded in the retrieval trace.
`retrieval.k` limits initial ranked units; necessary source expansion can return
more than that number. There is no silent character truncation or general instruction
that the last record is automatically current.

The evidence renderer groups related entity/event claims, distinguishes source
report dates from event-date intervals, displays plans, uncertainty, quantities and
explicit links, and includes original quoted dialogue. It does not claim that the
retrieved set is an exhaustive inventory.

With distillation enabled, Luna writes a source-cited evidence brief. GPT-4o mini
receives **the brief, the same basic extracted fact records, and all original
retrieved sources**, with statement annotations when enabled. Citation checks reject
unknown source IDs; they cannot prove the brief is true or complete. The source
appendix is intentional: the brief is an additional organization step, not the only
surviving evidence.

## Add your own sessions

Save a local JSON file such as `data/sessions.json`:

```json
[
  {
    "session_id": "shopping-2026-12-15",
    "reported_at": "2026-12-15",
    "messages": [
      {"role": "user", "speaker": "Joo", "dia_id": "u1", "content": "Yesterday I bought two notebooks."},
      {"role": "user", "speaker": "Joo", "dia_id": "u2", "content": "Correction: three notebooks, not two. I might give one away next month."}
    ]
  }
]
```

Then run:

```bash
python -m mnemo_luna --config configs/openrouter.json ingest \
  --sessions data/sessions.json --user joo
python -m mnemo_luna --config configs/openrouter.json context \
  --user joo --question "How many notebooks did I buy?"
python -m mnemo_luna --config configs/openrouter.json ask \
  --user joo --question "How many notebooks did I buy?"
```

`context` renders evidence without a generation call; it can make embedding requests
when the required vectors are not cached. `ask` prints the answer, brief, receipts,
call counts, citation status and warnings. Add `--include-evidence` to include the
full assembled evidence in its JSON output.

The Python API uses the same workflow:

```python
import json
from pathlib import Path
from mnemo_luna import Memory

config = json.loads(Path("configs/openrouter.json").read_text())
with Memory.from_config(config) as memory:
    memory.add(
        [{"role": "user", "speaker": "Joo", "content": "I moved to Seoul in May 2024."}],
        user_id="joo",
        session_date="2024-06-01",
        session_id="move-report-1",
    )
    print(memory.build_context("Where does Joo live?", user_id="joo"))
    result = memory.answer("Where does Joo live?", user_id="joo", distill=False)
    print(result["answer"])
```

The argument order follows `add(messages, user_id, ...)` and
`answer(query, user_id, ...)`. `search()` returns the retrieval bundle, including
facts, sources and trace, rather than the old mnemo list-of-hits format.

Use a stable explicit session ID for each genuine occurrence. Reusing an ID with
different dialogue or date raises an error. With no supplied ID, a content/date
hash makes repeated identical input idempotent. Separate occurrences with identical
text therefore need separate caller-supplied IDs.

Dates must be ISO `YYYY-MM-DD` or omitted/`null`. An omitted report date stays unknown.
The optional `--as-of YYYY-MM-DD` argument on `ask` and `context` applies a knowledge
cutoff to **report dates**, before retrieval and embeddings. Later reports are
excluded even if they describe earlier events; sessions with unknown report dates
are excluded when a cutoff is supplied.

## Embeddings: OpenRouter, your BGE endpoint, or BM25

The supplied config uses OpenRouter `openai/text-embedding-3-small`, with expected
dimension 1536. This avoids depending on the unavailable private BGE endpoint. It
is a different encoder from the historical `bge-m3-ko` campaigns and must be treated
as a changed component in comparisons.

To use your authorized BGE-compatible server, copy the config to `configs/local.json`
and replace its `embeddings` section with your real endpoint and deployment revision:

```json
{
  "enabled": true,
  "model": "bge-m3-ko",
  "base_url": "http://YOUR_BGE_HOST:PORT/v1",
  "dims": 1024,
  "batch_size": 64,
  "api_key_env": "BGE_API_KEY",
  "api_key_file_env": "BGE_API_KEY_FILE",
  "revision": "REPLACE_WITH_DEPLOYMENT_REVISION",
  "trust_env": false
}
```

For an intentionally keyless local server, set `BGE_API_KEY=none`; otherwise use its
authorized private key source. `trust_env: false` bypasses proxy environment
variables for that endpoint. Luna and the reader continue to use OpenRouter.

For retrieval with no embedding service, set `"enabled": false` in the embeddings
section. That explicitly selects BM25. A requested hybrid search that encounters an
embedding error fails; it does not silently switch to BM25.

Embedding caches include exact text, endpoint, model, configured revision and
dimension identity. Responses are validated for vector count, index ordering,
dimensions, finite values and nonzero directions. No placeholder vectors or silent
input truncation are used.

## Import original mnemo conversations

Import an original mnemo `sessions.json`, or a list with `session_id`, `reported_at`
and `turns`/`messages`:

```bash
python -m mnemo_luna --config configs/openrouter.json migrate \
  --sessions /path/to/original/sessions.json --user joo
```

The default migration imports **raw conversations only**, with zero generation
requests. Existing derived facts, summaries, metadata labels and update cards are
not imported as newly validated memories. To build the new schema from those same
sources, run the command with `--extract`:

```bash
python -m mnemo_luna --config configs/openrouter.json migrate \
  --sessions /path/to/original/sessions.json --user joo --extract
```

A bank containing only derived items is not enough for this migration. Original
turns and their source identities are required. The original files are not modified.

## Persistence, failures and reproducibility

SQLite stores raw sessions, validated extractions, caches and safe request receipts.
The supplied database path is `data/mnemo_luna.sqlite3`. Raw sessions are committed
before extraction so an API or schema failure does not erase the source. Failed
extractions remain visible and are not cached as empty successes. An intentional
retry requires `ingest --retry-failed` on the same sources.

For a worker that crashed after reserving a session, first stop that worker, then
use `recover-pending --user USER --session SESSION_ID`. This marks the pending record
as failed without an API request; a later explicit ingest retry can resume it.

Extraction identity includes the source content, full prompt and schema, role
configuration and configured model revision. Changing extraction configuration for
an already extracted session requires a separate store, keeping comparisons from
silently mixing writers. Provider aliases are initially marked
`provider-alias-unpinned`; an alias receipt is not proof of immutable model weights.

No default character or output-token cap is imposed. Incomplete, truncated,
reasoning-only, invalid-JSON and failed network responses remain failures. Any
provider-side limits still apply and should be recorded during live evaluation.

Keep credentials, local endpoint configuration, conversation databases and raw run
outputs out of Git. Source evidence and exported sessions may contain private text.
The included synthetic examples are safe fixtures, not benchmark data.

## Validation status and next work

The local tests cover data provenance, temporal precision, retrieval dependencies,
failure handling, cache identities and call accounting. They establish implemented
behavior, not Luna's extraction quality or an increase in LoCoMo, LongMemEval or BEAM
answer accuracy.

No hidden-state probe, trained selector or new Gemma checkpoint is deployed here.
The design is informed by the [earlier Gemma study](../gemma_memory_lab/runs/e4b-spark-20261214/DISCOVERY.md)
and the supplied mnemo excerpts, while its end-to-end benefit remains to be measured.
For a focused continuation, read [ASTRA_START_HERE.md](ASTRA_START_HERE.md).
