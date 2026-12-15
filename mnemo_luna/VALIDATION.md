# Validation — 2026-12-15

## Version 0.3.0

263 local tests passed under Python 3.12. The v0.3.0 wheel installed in a clean
target directory and ran the offline demo with three validated facts. Its packaged
judge template loaded in the dry run for four settings over 636 development questions.
The paired run with mocked completions exercised dense retrieval, source isolation,
grading, recovery and resumption. The [real LoCoMo diagnostic](docs/LOCOMO_RESULTS.md)
measures source recovery only. No live model grades are claimed.

## Prior source-grounded statement update — version 0.2.0

**188 automated tests passed on the complete updated package.** These are software
tests using local fixtures and mocked HTTP, not measured LLM answer accuracy.
The 134-test parent at `22ebca6` was first restored from GitHub and independently
run in full; its temporal integration tests passed as part of that baseline.

```text
python -m unittest discover -s tests -q
Ran 188 tests
OK
```

The additional checks cover:

- Sourced speech acts, conditional scope, attribution, and interpretation context;
  backward-compatible unknown defaults and original Korean/mixed-language quotes.
- Main reporter attribution kept separate from antecedent speakers; contextual
  dates can be sourced from an accepted proposal without changing its reporter.
- Required context recovered outside retrieval neighbors; no change to the search
  text/ranking from annotation fields; missing/foreign supporting sources rejected.
- Both direct and distilled paths preserve annotations. Distillation arms retain
  the same baseline fact scaffold and raw sources, so new labels are the difference.
- One extraction generation; one direct reader generation or two query-time
  generations with distillation. Prepared evidence cannot accidentally cross users.
- Matched-evidence evaluation, source/label separation, fixed planned denominators,
  run/output identities, invalid grades, complete rubric criteria, and failure rows.

The eight-question synthetic panel validates without credentials or network. Its
three-repeat direct plan contains 9 shared session extractions and 48 answer rows
(8 questions × 2 arms × 3 repeats). This is a planned real-model check; it has **not**
been generated or graded in this environment. A runnable comparison is not a result.

Current environment: Python 3.12.16, HTTPX 0.28.1, Pydantic 2.13.4, NumPy 2.3.5.
Python versions other than 3.12 were not executed here.

The current 0.2.0 package also built and installed successfully with
`pip install --no-deps --no-build-isolation --target /tmp/mnemo-luna-v020-verify .`.
From outside the source directory, the installed package ran the offline demo
with zero generation requests and validated the 48-row paired comparison plan.

The extraction prompt is `mnemo-luna-3-source-semantics`. New fields are model
interpretations. Exact quote validation establishes linkage, not semantic truth.
The new comparison isolates presentation on shared new extractions; it does not
measure a whole-system gain over the original mnemo or old DPO campaign.

**Live limitation:** no OpenRouter credential or authorized WSL key file is mounted
here. No live Luna/mini result, dense endpoint validation, or LoCoMo/LME/BEAM gain
has been measured for this update. Use [the paired test](docs/PAIRED_EVALUATION.md)
with the saved key in the authorized environment, then the frozen independent judge.

## Historical validation of the initial implementation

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

## Initial implementation: live work not performed here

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

## Historical temporal-program-only validation — 2026-12-15

15 new standalone engine tests passed locally, using the exact engine source and
an import-only adaptation of tests/test_temporal_ops.py. Added four package-level
integration tests for source-grounded multilingual extraction, local temporal
anchor retrieval, the new demo fixture, and rejection of programs without source
expressions. The previous 115-test result above belongs to the parent commit.
At that earlier step, the full updated suite and live model behavior had not been
executed. The current full-package test result above supersedes that software-test
limitation; live model behavior remains untested. See docs/TEMPORAL_PROGRAMS.md.
