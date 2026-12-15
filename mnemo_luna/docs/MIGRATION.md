# From the original mnemo handoff to Mnemo Luna

## What this addition changes

The canonical internal `pdca-1 @ 0b8a885` checkout is not available in this
workspace. This package is a standalone implementation of the agreed changes,
using the same public workflow names. It does not claim byte-for-byte behavior
or binary storage compatibility with that checkout. The preserved source handoff
is [../gemma_memory_lab/reference/received_handoff.md](../../gemma_memory_lab/reference/received_handoff.md).

| Original handoff behavior | This package |
| --- | --- |
| Adjacent distinct facts in a broad profile slot can create `previously -> now` | No generated update cards; preserve explicit, quoted correction links and both claims |
| Speaker label can conflate the reporter with the subject | Source speaker/role and fact subject entity are separate |
| Relative dates can lose precision or use the wrong anchor | Keep literal expression, explicit anchor scope, calendar interval, ambiguity and report date |
| Fallback source can be the first dialogue turn | Unknown IDs or altered quotes reject the extraction; raw dialogue survives |
| Same text can share a pseudo-document ID | Session-scoped occurrence IDs; search views of one fact collapse by that fact's ID |
| Structured-output attempt can fall through to a second API call | Direct JSON object request plus local validation; no automatic generation retries |
| Empty extraction can mask API failure | Failed extraction has a persisted status and safe receipt; failed output is not cached |
| Distill branch bypasses the normal evidence builder | Both modes use the same retrieval and grouped context; optional brief retains original retrieved sources |
| Cache can omit prompt/encoder identities | Cache keys bind exact source/text, model, endpoint, configured revision, schema and prompts |

The client does not fetch anything from APEX or require a local Gemma server.
It uses the requested Luna extractor/distiller and GPT-4o-mini reader over OpenRouter.

## Updating from Mnemo Luna 0.1 to 0.2

Existing normalized sessions remain readable. New annotation fields default to
unknown/empty when absent; no extra LLM request runs during loading. Extraction
under prompt `mnemo-luna-3-source-semantics` has a different identity, so use a new
database for re-extraction. Re-ingesting the same ready session into its old store
with changed extraction settings is deliberately rejected instead of silently
overwriting the baseline. The paired evaluation command creates its own store.

The `statement_annotations` configuration flag defaults to `true`. Setting it to
`false` changes evidence rendering only: the same source dependencies are available
in both rendering arms. It is not a rollback of the writer or retrieval implementation.

## API changes to make at the call site

```python
import json
from mnemo_luna import Memory

config = json.load(open("configs/openrouter.json", encoding="utf-8"))
with Memory.from_config(config) as memory:
    memory.add(messages=turns, user_id="u1", session_id="session-001",
               session_date="2026-12-15")
    context = memory.build_context(query="Where does Joo live?", user_id="u1")
    answer = memory.answer(query="Where does Joo live?", user_id="u1", distill=False)
```

Use keyword arguments. In the original handoff the smoke snippet reverses some
positional arguments. Here `add(messages, user_id)` and `answer(query, user_id)`
are the supported order. `search()` returns an auditable evidence bundle rather
than the original list of hits. Config sections are `extractor`, `distiller`,
`reader`, `embeddings`, `retrieval`, `storage`, `use_distill`; old options are not
silently accepted or discarded.

## Migrate original sessions, keeping the old store

Use the actual `sessions.json` from one user's original mnemo directory. Do not
pass `append_items.json` or a derived campaign bank and call it raw evidence.

```bash
python -m mnemo_luna --config configs/openrouter.json migrate \
  --user u1 --sessions /path/to/original/users/USER_SLUG/sessions.json
```

This imports original turns and report dates without any generation requests.
It ignores old extracted facts, summaries and update cards because their source
links and richer semantics have not been validated in the new schema. Missing
dates remain unknown. Non-ISO dates require an explicit, reviewed normalization
before import; the program never guesses a timezone or date.

To construct the new entity/event memory from those same sessions:

```bash
python -m mnemo_luna --config configs/openrouter.json migrate \
  --user u1 --sessions /path/to/original/users/USER_SLUG/sessions.json --extract
```

Each new or raw-only session gets one Luna extraction request. An identical
already-extracted session is reused; the same session ID with changed content or
extraction settings is rejected. For a new experimental configuration, use a
separate database rather than silently overwriting the baseline.

The adapter imports supplied textual captions but does not create captions from
image bytes or URLs. No vision-generation call is hidden in ingestion.

## Failure and recovery

An invalid or interrupted extraction does not erase the source. Queries can still
retrieve its raw dialogue, with the extraction status shown as a warning. A
manual retry is a separate measured attempt:

```bash
python -m mnemo_luna --config configs/openrouter.json ingest \
  --user u1 --sessions /path/to/sessions.json --retry-failed
```

If a process crashed while a session was marked `pending`, first stop that old
worker, then explicitly mark the pending session recoverable:

```bash
python -m mnemo_luna --config configs/openrouter.json recover-pending \
  --user u1 --session session-001
```

This command sends no API request. Re-ingestion with `--retry-failed` may reuse a
validated extraction cache if the prior worker reached that stage. It never
silently starts a competing request while a session remains pending.

## Bounds on what is implemented

- Entity and event IDs are local to a session. Cross-session identity resolution
  and update-link inference are not automatic. Related source records can still
  be retrieved together; the reader receives both with provenance.
- Relative-time anchor selection is a model assertion. The explicit `unknown`
  option avoids forcing historical quoted speech onto the report date, but it
  does not prove the model chose the right anchor.
- The code verifies schema, IDs, exact quote spans and calendar operations. It
  does not verify that a quote entails a fact, that a link is semantically valid,
  or that every relevant event has been retrieved.
- A source line or extracted quantity is not automatically an additive event.
  No deterministic counter/summer produces a total from an unproven inventory.
- A JSON API failure, invalid brief or embedding failure is surfaced; there is no
  unreported fallback model or extra repair generation.
- SQLite supports this single-process API and durable storage. Every query
  rebuilds the in-memory search views from that user's stored sessions; large
  deployments may need index persistence without changing these semantics.
