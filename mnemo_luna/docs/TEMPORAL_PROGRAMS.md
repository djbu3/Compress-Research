# Typed multilingual temporal programs

The v2 extractor maps natural-language time expressions into a constrained
operation, not an LLM-computed date. This is part of the existing single Luna
extraction call. The original literal expression and exact source quote remain.
Calendar arithmetic runs in Python. The canonical gloss is for reading/search;
the program's numeric fields, not the gloss, drive execution.

For a report dated 2026-12-15:

| Source expression | Program | Result |
|---|---|---|
| 어제 | shift(-1, day) | 2026-12-14 |
| 그저께 | shift(-2, day) | 2026-12-13 |
| 三日前 | shift(-3, day) | 2026-12-12 |
| 지난달 | period(-1, month) | 2026-11-01 through 2026-11-30 |
| 다음 주 금요일 | weekday(1, friday) | 2026-12-25 (Monday-based ISO week) |
| 2–3일 전 | offset_range(-3, -2, day) | 2026-12-12 through 2026-12-13 |
| 며칠 전 | unknown | no precise date |
| 3년 동안 | duration(3, year) | duration only |
| 매주 월요일 | recurrence(1, week, monday) | schedule only, no implied occurrence |

Example event_time for the first case:
```json
{"expression":"어제","anchor":"report_date","anchor_fact_id":null,"program":{"kind":"shift","canonical":"yesterday","offset":-1,"unit":"day"}}
```

The normalized record includes expression, canonical_expression, program, anchor
scope, inclusive start/end, precision, ambiguity and resolution_method. Absolute
dates use explicit year/month/day components, with omitted components left unknown.
Explicit ranges use ISO endpoints. Periods retain their full calendar interval.
Month/year point shifts clamp to the last valid day; use them only for a specified
point offset, not a vague period. Week arithmetic uses Monday as the first day.
Ambiguous bare weekday wording is not silently assigned a convention.

## Temporal dependencies

Use anchor="fact" and anchor_fact_id="f2" to refer to another fact in the same
extraction. A "two days before the interview" shift can resolve after the
interview's date has been resolved. Dependencies are namespaced, recovered by
retrieval, and included with source quotes. Imprecise anchor bounds propagate
to the relative result. Missing, self or cyclic references do not assert a date.
Duration, recurrence and before/after ordering are symbolic. A schedule or
planned date is not evidence of actual completion.

Cross-session identity resolution and automatic rescheduling are NOT implemented.
A reference whose event is unavailable remains unknown. Hour/minute and timezone
arithmetic, complex recurring schedules and arbitrary nested temporal expressions
are not supported; preserve the original phrase and use unknown for those cases.

## Safeguards

Strict operation types reject malformed argument shapes. A small multilingual
exact-expression guard and the prior deterministic parser check recognized
expressions for inconsistent values/precision. Disagreement leaves bounds
unresolved; the original expression and proposed interpretation remain visible.
The guards cannot independently prove all model interpretations, anchors or
semantic bindings correct. Unsupported phrases can be understood by Luna, but
are not automatically verified simply because the calculation succeeded.

Old extracted payloads without programs continue through the legacy parser with a
warning; already persisted memories remain readable. The schema and prompt version
change the extraction identity. To regenerate older sessions, use a separate
database and ingest/migrate the original sources; do not overwrite the incumbent.
The final reader receives computed temporal annotations even after optional
distillation, so they do not depend on Luna repeating the calculation correctly.

## Test status

The 15 standalone temporal-program tests were executed locally against Pydantic
2.13.5, with byte-identical engine source and the test import adapted for the
standalone directory. Four repository integration tests were added; the complete
package suite and live Luna output must be rerun on the checked-out branch. No
benchmark gain, multilingual semantic accuracy, or live API validation is claimed.

```bash
python -m unittest discover -s tests -v
python -m mnemo_luna demo --offline
```
