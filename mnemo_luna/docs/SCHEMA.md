# Source-linked extraction schema

This page documents the strict payload and stored representation. In version 0.3,
the [compiler configuration](COMPILER.md) requests span IDs and validates components
before applying the strict validator to the retained records.

One extraction response contains `entities`, `facts` and `summary`. The complete
JSON Schema is returned by `mnemo_luna.schema.extraction_schema()`. Core fields are
required; use `null` for an unknown optional value and `[]` for no links/aliases.
Backward-compatible temporal-program and statement-annotation additions have
explicit defaults in that schema. The new extraction prompt asks for them; older
payloads remain readable without guessing their missing semantics.
Unexpected fields, coercions and malformed references fail the entire extraction.
The caller keeps raw turns even when extraction fails.

Version 0.2.0 adds `speech_act`, `qualifiers` and `context_evidence`. Their exact
shape, derived source attribution, examples and limitations are documented in
[STATEMENT_SCHEMA.md](STATEMENT_SCHEMA.md). Missing speech acts remain `unknown`;
they are not inferred from an event's status or a source's speaker.

## Input boundary

`normalize_turns(messages, session_id)` accepts a plain user string or a list of
turn objects. It retains `role`, `speaker`, `content` (or `text`), `dia_id`, source
position and supplied textual `caption` / `image_caption` / `img_caption` /
`blip_caption` fields. Captions are marked as provided image captions. Image pixels
are not interpreted by this text-only package. Duplicate dialogue IDs are rejected.
Other fields, including benchmark gold answers and evidence labels, are excluded.

Source IDs have the form `S1::turn:D1%3A3`; the session and local ID are percent
escaped so delimiters do not create collisions. Use the IDs supplied in the writer
prompt exactly. A quoted source's speaker and a fact's subject are different fields:
an assistant can talk about the user without becoming the subject of that fact.

## Example extraction response

Given a turn with ID `S1::turn:t0`, speaker `Joo`, and text
`I bought two books last month.`, the response can be:

```json
{
  "entities": [
    {"id": "joo", "name": "Joo", "kind": "person", "aliases": []}
  ],
  "facts": [
    {
      "id": "f1",
      "text": "Joo bought two books last month.",
      "subject": "joo",
      "predicate": "bought",
      "object_text": "books",
      "object_entity": null,
      "kind": "event",
      "status": "completed",
      "negated": false,
      "event_id": "purchase_1",
      "event_time": {"expression": "last month", "anchor": "report_date"},
      "quantity": {"value": "2", "unit": "books"},
      "evidence": [
        {"source_id": "S1::turn:t0", "quote": "I bought two books last month."}
      ],
      "links": []
    }
  ],
  "summary": {
    "text": "Joo reported buying two books last month.",
    "evidence": [
      {"source_id": "S1::turn:t0", "quote": "I bought two books last month."}
    ]
  }
}
```

### Entities and relations

Entity `kind` is `person`, `organization`, `place`, `object`, or `other`. A name or
literal alias must occur in the source text or speaker labels; every listed alias
must occur there. Canonical names can differ from a source name only with a literal
alias. No fuzzy name matching or cross-session entity merging is performed. Even
identical names can refer to different people.

Fact `kind` is `state`, `event`, `preference`, `instruction`, or `other`. `subject`
and `object_entity` refer to local entity IDs or are `null`. `predicate` names the
relation; `object_text` retains its descriptive value. A fact represents one
source-supported claim, with full names, units, conditions and negatives needed to
interpret it. Fact words are not capped by the schema.

`status` is `completed`, `ongoing`, `planned`, `cancelled`, `uncertain`, or
`reported`. Use `reported` when the source states a claim but does not establish a
specific event status. `negated` separately records explicit negation. A plan to
sell an object is not a completed sale; a cancelled plan is not a completed event.
Do not infer missing status details. `quantity.value` is a finite decimal **string**
and `quantity.unit` names the units; unknown quantities remain `null`. A record can
describe multiple units, so record count is not automatically the answer count.

`event_id` identifies an occurrence within this session only. It groups claims
explicitly about that same event. It does not claim a global event identity or
merge repeated similar events across sessions. A shared broad subject or category
does not prove that two claims refer to the same event.

### Source evidence and explicit links

Every fact has nonempty `evidence`: exact quote strings paired with the source IDs
that contain them. A nonempty summary also requires evidence. Empty or incorrect
citations are rejected; the code never substitutes the session's first turn.

`links` optionally contains `relation`, `target_fact_id`, and its own nonempty
`evidence`. Supported relations are `corrects`, `contradicts`, `same_event`,
`supports`, and `causes`. Targets must be other facts in the same extraction; all
quote checks still apply. Correction cycles are rejected. Emit relations only when
explicitly supported by the source. These are concise relationships between claims,
not stored private reasoning or speculation.

**No link is automatically applied as truth.** In particular, `corrects` does not
delete, deactivate, or overwrite the earlier fact. Both versions and their source
material remain available. The code generates no `previously → now` cards from
adjacent entries or shared fact categories. Cross-session correction resolution is
left to the reader using the retrieved source evidence; it is not silently guessed
by a string-matching rule.

Exact quotation and valid IDs establish source linkage. They cannot establish that
a paraphrase is entailed, that an entity relation is correct, or that all relevant
events were extracted. Those remain empirical model-quality questions.

## Report date and event time

**Current v2 schema:** [Typed multilingual temporal programs](TEMPORAL_PROGRAMS.md).
The legacy expression/anchor-only examples and parser behavior below remain valid
for earlier payloads. New Luna extraction emits a program plus its literal source
expression and explicitly chosen report-date, local-fact, or unknown anchor.
The program is executed by Python; the text parser now provides a compatibility
path and a limited independent check, rather than the primary semantic interface.


`reported_at` comes from the caller's session date, not from the extraction model.
It is an ISO date (`YYYY-MM-DD`) or `null`. It records when information became
available. It does not become an event date when no event time is stated.

The model returns a literal `event_time.expression`, drawn exactly from one of the
fact's cited quote spans, and a required `event_time.anchor`: `report_date` or
`unknown`. Use `report_date` only when the phrase is anchored to the current
conversation date. Historical quotations, diary entries, forwarded messages, or
other uncertain anchors must use `unknown`. For example, `Yesterday` inside a
2020 diary quoted in a 2025 conversation must not silently become yesterday in
2025. Absolute date expressions can resolve even when the relative anchor is
unknown. Selecting an anchor is still a model semantic judgment, not an independent
proof; the schema makes that judgment explicit. The deterministic resolver adds:

| Field | Meaning |
|---|---|
| `expression` | Original source phrase, preserved |
| `start`, `end` | Inclusive ISO calendar bounds, or `null` |
| `precision` | `day`, `week`, `month`, `year`, `range`, or `unknown` |
| `anchor` | The report date only when explicitly selected as anchor, otherwise `null` |
| `anchor_scope` | The extractor's `report_date` or `unknown` anchor decision |
| `ambiguous` | Whether interpretation remains unresolved |
| `candidates` | Illustrative possibilities for ambiguous expressions; never asserted dates |
| `note` | Normalization rule or reason for leaving the phrase unresolved |

Examples with report date `2024-03-31`:

| Source phrase | Stored event time |
|---|---|
| `yesterday` | `2024-03-30`, day precision |
| `last month` | `2024-02-01` through `2024-02-29`, month precision |
| `last year` | `2023-01-01` through `2023-12-31`, year precision |
| `last week` | ISO Monday–Sunday week, week precision |
| `last Friday` / `this Friday` | Unresolved; convention candidates shown separately |
| `last weekend` | Unresolved; illustrative Saturday/Sunday candidates |
| `a few days ago` | Unresolved; no invented `few = 3` assumption |
| `May` | Unresolved; no year fabricated from report date |
| no expression | Unknown event time; report date remains separate |

Explicit ISO dates, English dates with years, calendar months/years, explicit ISO
date ranges and a small set of Korean date spellings are supported. Unsupported
expressions are retained rather than guessed. Relative days require a report-date
anchor explicitly selected by the extractor. Relative month/year expressions retain their period precision, including
phrases such as `two months ago`. Relative weeks use week precision unless the
source explicitly says `exactly ... weeks ago`. Week ranges use ISO calendar weeks;
that convention is recorded. A duration such as `for three years now` does not
silently become an event's exact start date.

Normalized entity, event and fact IDs receive the session namespace. Validated
facts additionally carry `source_ids`, `subject_name`, `object_name`, and
`reported_at`; links and summaries carry `source_ids`. These fields support
deterministic retrieval and readable evidence rendering without another model call.
