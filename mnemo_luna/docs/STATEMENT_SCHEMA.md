# Source-grounded statement semantics

The extractor can annotate how a claim was expressed and the source context needed
to interpret it. This uses the existing single extraction response. Local code
validates references, preserves distinct sources, and derives attribution from the
recorded turns. It does not execute world-state changes, decide that a condition
has been satisfied, or prove that the extractor's interpretation is true.

## New extraction fields

Each fact accepts these backward-compatible fields:

| Field | Values | Missing-field behavior |
|---|---|---|
| `speech_act` | `assertion`, `question`, `request`, `instruction`, `recommendation`, `preference`, `unknown` | `unknown` |
| `qualifiers` | A list of sourced conditions, scopes, or attributed claims | `[]` |
| `context_evidence` | Original source quotations needed to interpret the fact | `[]` |

`speech_act` records an extracted interpretation of what the speaker is doing.
Existing `status` and `negated` remain separate. A recommendation is not an adopted
preference; a question is not evidence that its proposition occurred. Uncertainty
is not equivalent to negation. No speech act is inferred from an older fact's
`kind` or `status` when the new field is absent.

A qualifier has exactly three input fields:

```json
{
  "kind": "scope",
  "text": "Only the analytics service.",
  "evidence": [
    {"source_id": "scope::turn:t1", "quote": "Only for the analytics service."}
  ]
}
```

Its `kind` is `condition`, `scope`, or `attribution`. Its `text` is a nonblank
interpretation or concise paraphrase. Its `evidence` must contain at least one
exact, nonblank quotation from a known turn in the same extraction session.
Additional fields are rejected. The same quotation checks apply to every entry
in `context_evidence`.

## Example: a recommendation followed by a conditional request

Source conversation:

| Source ID | Speaker | Original text |
|---|---|---|
| `scope::turn:t0` | Assistant | You could use PostgreSQL. |
| `scope::turn:t1` | Joo | Only for the analytics service. |
| `scope::turn:t2` | Joo | If the migration passes, use that. |

The new fields on the fact representing the final request can be:

```json
{
  "speech_act": "request",
  "qualifiers": [
    {
      "kind": "condition",
      "text": "The migration must pass.",
      "evidence": [
        {"source_id": "scope::turn:t2", "quote": "If the migration passes"}
      ]
    },
    {
      "kind": "scope",
      "text": "Only the analytics service.",
      "evidence": [
        {"source_id": "scope::turn:t1", "quote": "Only for the analytics service."}
      ]
    }
  ],
  "context_evidence": [
    {"source_id": "scope::turn:t0", "quote": "You could use PostgreSQL."}
  ]
}
```

The fact's ordinary `evidence` still cites the request itself. The antecedent and
scope are additional interpretive dependencies. The underlying source quotations
remain available for the reader to judge whether the interpretation is warranted.
The code neither converts this request into a completed migration nor installs an
unconditional global preference for PostgreSQL.

## Fields derived by Python

After validation, the normalized fact contains:

- `source_ids`: unique original IDs from the fact's ordinary assertion evidence.
- `qualifiers[*].source_ids`: unique IDs from that qualifier's evidence.
- `context_source_ids`: the ordered union of qualifier evidence IDs, followed by
  IDs in `context_evidence`. IDs can overlap `source_ids`; no source is invented.
- `reporters`: one `{source_id, speaker, role}` record per distinct ID in
  `source_ids`, copied from the original turn rather than supplied by the model.

These derived fields are not accepted in extraction output. This keeps a model
from submitting a replacement speaker or bypassing the exact-quotation checks.
Different occurrences with identical text retain different source IDs. Repeated
citations to the same source do not create additional reporters.

`reporters` describes the source turns, not an inferred original author inside a
quotation. If Joo says that Bob made a statement, the recorded reporter remains
Joo. A sourced `attribution` qualifier can retain the reference to Bob without
rewriting the source speaker. A source speaker also remains distinct from the
fact's `subject` entity.

The consumer must recover both `source_ids` and `context_source_ids`, preserve
each qualifier beside its fact, and show the original quotations. A dependency
may be outside the immediate neighbors of the retrieved turn. It cannot refer
to an unavailable or different session through this schema.

## Limits and comparison design

Exact quotes establish source linkage. They do not prove the paraphrase, speech
act, condition, pronoun interpretation, or attribution semantically correct.
Unsupported interpretations with correctly linked quotes can still pass structural
validation; the tests explicitly preserve this distinction.

This change does not resolve cross-session identity, automatically apply
corrections, establish inventory completeness, or turn missing information into
zero. It adds no generation step. Multilingual source quotations retain their
original language; the code does not require an English rendering to validate
their linkage.

For a rendering ablation, keep facts, source dialogue, retrieval results, model
configuration, and questions identical. Compare the existing evidence view with
the same view plus the new annotations. Test additional context recovery as a
separate factor so extra evidence is not mistaken for a presentation gain.
Software tests establish these interfaces and safeguards. New LoCoMo, LongMemEval,
or BEAM accuracy remains an empirical question requiring matched reader/judge
evaluation and preserved failed rows.
