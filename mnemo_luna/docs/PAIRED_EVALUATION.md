# Test statement annotations with the same evidence

This comparison isolates how the new annotations are presented. Luna extracts
each session once. The original question retrieves one bundle. Both comparison
arms and every repeat receive exactly that bundle, including identical source
dialogue. Only the statement-annotation rendering flag changes.

| Arm | New extraction and retrieved sources | Explicit statement annotations |
|---|---|---|
| `control` | Identical shared records | Hidden |
| `statement_annotations` | Identical shared records | Shown |

Existing event-time annotations, status, negation, facts, and raw dialogue remain
in both arms. Newly recovered context sources also remain in both arms. Therefore
this comparison does **not** measure improved extraction, additional evidence
recovery, the original mnemo baseline, or replacement of the whole memory system.
Those require separate controlled experiments.

The direct comparison uses one GPT-4o-mini generation per arm, question, and repeat.
With distillation enabled, each arm instead uses one Luna brief and one mini answer;
the same original source appendix and baseline fact scaffold (text, status, negation
and source IDs) survive in BOTH arms. The new annotations also survive beside that
scaffold in the treatment arm. This avoids confusing extra fact retention with an
annotation effect. In this setting the treatment can influence
both the brief and the final reader, so it is a whole two-stage presentation test.
No decomposition, verifier, automatic retries, or judge requests are added.

## Run the synthetic check

The shipped eight-question panel is invented development material. It exercises
conditional scope, recommendations, negation, cross-session scope, corrections,
mixed-language time, attribution, and a distant antecedent. It is not LoCoMo,
LongMemEval, BEAM, or an independently held-out quality benchmark.

Validate the panel and print the execution plan without credentials or HTTP:

```bash
python -m mnemo_luna --config configs/openrouter.json compare \
  --panel examples/semantic_panel.json --out data/semantic-smoke \
  --repeats 3 --no-distill --prepare-only
```

Run the paired real-model check in the environment with the existing authorized
OpenRouter key:

```bash
python -m mnemo_luna --config configs/openrouter.json compare \
  --panel examples/semantic_panel.json --out data/semantic-smoke \
  --repeats 3 --no-distill
```

Use a new output directory for each run. Existing directories are rejected without
overwriting their files. `--distill` enables the two-generation query path. Embedding
requests are accounted for separately. Empty evidence can produce a deterministic
insufficient-information response with no generation.

Programmatic interfaces:

```python
from mnemo_luna.evaluation import validate_panel, comparison_plan, run_comparison

normalized = validate_panel(panel)
plan = comparison_plan(config, normalized, repeats=3, distill=False)
summary = run_comparison(config, normalized, "data/new-comparison", repeats=3, distill=False)
```

`validate_panel` and `comparison_plan` make no network requests. `run_comparison`
can receive an injected `client` and `embedder` for software integration tests.

## Supply natural conversations

The panel format is strict JSON:

```json
{
  "schema_version": 1,
  "name": "Frozen natural-conversation panel",
  "split": "development",
  "histories": [
    {
      "user_id": "history-1",
      "sessions": [
        {
          "session_id": "session-1",
          "reported_at": "2026-12-15",
          "messages": [
            {"role": "user", "speaker": "User", "content": "Original dialogue."}
          ]
        }
      ]
    }
  ],
  "questions": [
    {
      "qid": "question-1",
      "user_id": "history-1",
      "question": "The original benchmark question",
      "as_of": "2026-12-15",
      "evaluation": {"gold": "Offline reference answer"}
    }
  ]
}
```

Dates are ISO days or null. An omitted date stays unknown. The optional `as_of`
cutoff filters report dates before retrieval; future reports cannot re-enter the
frozen evidence. Use unique histories and source conversation splits. Calling a
panel "holdout" does not make previously inspected examples unseen.

`evaluation` is the only accepted location for reference answers and rubrics.
Those values are written to a separate offline file and never passed into memory
extraction, retrieval, distillation, or answering. Benchmark ability labels and
arbitrary extra metadata are rejected. Original text and supplied textual captions
are preserved through the normal source normalizer.

BEAM-style rubric metadata can be supplied as:

```json
{
  "evaluation": {
    "rubric": [
      {"id": "criterion-1", "text": "The response states the applicable condition."},
      {"id": "criterion-2", "text": "The response does not assert an uncompleted event occurred."}
    ]
  }
}
```

The runner does not perform dataset downloads, decide which histories belong in
a frozen split, or convert official benchmark files automatically. Supply a panel
prepared from the authorized original sources and the already frozen protocol.

## Outputs and failure handling

The output directory is private and contains source conversations, generated
answers, evaluation labels, and a local database. It must not be committed to Git.
Files are created with user-only permissions; the directory is created as `0700`.

| File | Contents |
|---|---|
| `manifest.json` | Run ID, all expected answer/criterion IDs, panel/config/schema/prompt hashes, model identities, call structure, counterbalance rule |
| `extraction.jsonl` | One result per session, including failures and request receipts |
| `evidence.jsonl` | One frozen bundle and evidence hash per question |
| `answers.jsonl` | Every planned arm/repeat result, including failed rows, output hashes, and receipts |
| `evaluation.json` | Reference answers and rubric text for later offline grading |
| `grades.template.json` | Exact answer identities for an independent grading pass |
| `summary.json` | Execution counts and unresolved validation status |
| `memory.sqlite3` | Isolated raw conversations, validated extractions, and caches |

The configured production database is not reused. Credential file paths and
contents are excluded from exported configuration identities. Provider option
dictionaries are represented by hashes, and URL user information/query parameters
are removed from exported endpoint identities.

`extraction.jsonl` and `evidence.jsonl` also report `annotation_presence`: number
of facts, non-unknown speech acts, qualifiers, and facts with interpretation context.
Inspect these before interpreting a null result. A schema-valid writer can omit
optional annotations; presence counts do not establish that its annotations are correct.

Each question/repeat uses a reproducible arm order based on the question ID and
repeat parity. Adjacent repeats reverse the order. Evidence is retrieved once,
and its hash must match across both arms and all repeats. The writer is also
shared across repeats; this study measures reader/distiller variation conditional
on that extraction, not variation across independent writer runs.

An extraction failure retains raw dialogue in the normal store. Later answers
explicitly identify `degraded_extraction`, eligible failed sessions, and whether
retrieved sources used the raw fallback. These rows cannot silently masquerade as
successful executions of the complete new pipeline. Retrieval or answer failures
also produce rows; no automatic retry replaces the original outcome.

The runner does not skip failed questions from the denominator. A process that is
killed externally can leave an incomplete artifact set; compare completed rows
with `manifest.json`'s planned count before grading or reporting results.

## Import independent grades

No model judge is invoked by the production path or this runner. Grade both arms
with the same frozen independent protocol after generation. Preserve the original
grades alongside any repeated-grading results.

For binary evaluation, fill the template's protocol and set each row's `label` to
`CORRECT` or `WRONG`. The protocol requires a stable ID, judge model, and the actual
lowercase SHA256 of the exact judge prompt. Its `kind` is `binary`.

For rubric evaluation, use `kind: "rubric"`, remove `label`, and provide a complete
`scores` object for each question's frozen criterion IDs, with values `0`, `0.5`,
or `1`. The returned rubric metric is a macro average of each question's criterion
mean. It is kept separate from binary accuracy; it must not be called an official
BEAM leaderboard score unless it matches that benchmark's full scoring protocol.

```python
import json
from pathlib import Path
from mnemo_luna.evaluation import compare_grades

run = Path("data/semantic-smoke")
rows = [json.loads(line) for line in (run / "answers.jsonl").read_text().splitlines()]
grades = json.loads((run / "grades.independent.json").read_text())
manifest = json.loads((run / "manifest.json").read_text())
comparison = compare_grades(rows, grades, manifest=manifest)
```

The equivalent CLI is:

```bash
python -m mnemo_luna score --run data/semantic-smoke \
  --grades data/semantic-smoke/grades.independent.json
```

Grades must match the exact `row_id`, `qid`, `repeat`, `arm`, and `output_sha256`.
The frozen manifest is required: its full expected row set prevents dropping
both arms of an unsuccessful question and shrinking the denominator. Run IDs,
configuration/prompt/schema identities, common evidence hashes, and the frozen
criterion IDs prevent mixing different runs or silently omitting rubric criteria.
Duplicate grades, identity mismatches, modified answers, and incomplete answer
sets are rejected. Missing or invalid grades count as zero in the fixed-denominator
operational view and are reported separately. An incomplete or degraded panel
does not certify a winner. Three repeats do not create three independent copies
of the same conversation, and descriptive median scores are not significance tests.

Report paired fixes and regressions, per-repeat scores, source-conversation
variation, extraction failures, and grading sensitivity. Freeze a promising
configuration before testing untouched source histories. Passing software tests
or the synthetic panel does not establish a memory-accuracy improvement.
