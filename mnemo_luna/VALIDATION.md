# Validation — 2026-12-15

## Completed in this implementation workspace

**115 automated tests passed.** These are software regression and integration
tests, not generated model answers or benchmark accuracy measurements.

```text
python -m unittest discover -s tests -q
Ran 115 tests
OK
```

Coverage includes:

- Exact source ID/quotation validation; explicit relation validation; retained
  original dialogue and captions; no fallback citation or inferred update card.
- Event/report time separation; day/month/year/week precision; relative-anchor
  uncertainty including nested historical quotations; no guessed vague quantity.
- Sparse/dense ranking, fact-view deduplication, preserved distinct occurrences,
  source/neighbor/link recovery, report-date cutoff before all retrieval stages.
- A complete mocked HTTP flow: one write extraction; one direct reader request;
  optional second query-time generation for Luna distillation; original sources
  survive into the reader input. Mock requests exercise the real HTTP client.
- No retry on API/format/truncation failures; invalid brief stops before reader;
  safe error reporting; invalid reader citations are flagged without a repair call.
- Idempotent sessions, per-user isolation, reloads, extraction failure retention,
  explicit retry/recovery, cache identity changes, and no failed extraction cache.
- Indexed embedding reconstruction, exact-text reuse, encoder identities,
  dimensions, finite nonzero vectors, and explicit failure of invalid responses.
- CLI offline fixture, legacy-source migration, metadata exclusion and the shipped
  role configurations.

Packaging also passed using:

```text
python -m pip install --no-deps --no-build-isolation --target /tmp/mnemo-luna-install-check .
Successfully built mnemo-luna
Successfully installed mnemo-luna-0.1.0
```

The installed package's offline demo was executed from outside the source directory.
It uses an explicitly labeled fixed extraction fixture and sends zero network calls.
The example retains the two-notebook report, the explicit correction to three, the
separate planned pen purchase, and the January 2027 month interval.

Environment used: Python 3.12, HTTPX 0.28.1, Pydantic 2.13.4, SQLite and NumPy.
The project declares Python 3.10+; other Python versions were not run here.

## Not verified in this workspace

There is no OpenRouter credential in this environment and the user's private WSL
key file is not mounted here. No paid or live generation, dense API request,
LoCoMo/LME/BEAM replay, or model-quality improvement is claimed.

The primary OpenRouter API documentation and requested Luna model listing were
checked while implementing the client; see docs/PROVENANCE.md. Actual account
access, provider support and current returned model identity require the included
`doctor --live` / `demo --live` commands in the user's authorized environment.

Exact quotes establish source linkage, not semantic truth. The remaining empirical
questions are extraction quality, correct identity/anchor decisions, source coverage,
brief fidelity, and final answer accuracy under the fixed reader/judge protocol.

## Temporal-program update — 2026-12-15

15 new standalone engine tests passed locally, using the exact engine source and
an import-only adaptation of tests/test_temporal_ops.py. Added four package-level
integration tests for source-grounded multilingual extraction, local temporal
anchor retrieval, the new demo fixture, and rejection of programs without source
expressions. The previous 115-test result above belongs to the parent commit.
The full updated suite and live model behavior have not been executed in this
workspace. See docs/TEMPORAL_PROGRAMS.md for details and limitations.
