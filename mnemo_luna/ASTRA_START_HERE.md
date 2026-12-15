# Astra guide to the LoCoMo test for version 0.3.0

Use a separate checkout of `feature/mnemo-luna-compiler-20261215`. Run from the
`mnemo_luna` directory. Preserve the previous version, running BEAM process and
databases. The commands assume the usual dataset location and the existing local
OpenRouter credentials. Set `LOCOMO` to a different path if necessary.

## Run the local checks

```bash
python -m pip install -e .
python -m unittest discover -s tests -q
export LOCOMO="$HOME/code/data/locomo/locomo10.json"
python -m mnemo_luna --config configs/compiler.json demo --offline
python -m mnemo_luna.locomo_live --data "$LOCOMO" --split dev \
  --arms strict lexical no_history complete --workers 8 --repeats 3
```

Without `--live` the last command prints the plan without credentials, network
access or an output database. The development split has 117 sessions and 636
questions in conversations 41, 43, 47 and 49. The four settings share identical
writer requests. Expect at most 351 extractions and 7,632 answer attempts including
repeats. The source diagnostic is in [LOCOMO_RESULTS.md](docs/LOCOMO_RESULTS.md).

## Launch the model comparison

These commands use OpenRouter and incur usage. The doctor sends synthetic probes.
The live comparison sends the dataset to the configured endpoints. Keep all private
outputs local. If the original Mem0 file is available, pass `--judge-template` with
its path to every run. The provided text has a different hash from the historic
internal judge. Compare scores only within one matched protocol.

```bash
python -m mnemo_luna --config configs/compiler.json doctor --roles extractor distiller reader --live
python -m mnemo_luna.locomo_live --data "$LOCOMO" --split dev \
  --arms strict lexical no_history complete --workers 8 --repeats 3 \
  --out data/locomo-v03-dev --live
```

For a smaller first comparison, choose `--split conv-49` and a fresh path such as
`data/locomo-v03-conv49`. Different runs do not share private response journals.

| Setting | Question it answers |
|---|---|
| `strict` | How does the original strict writer and reader policy perform inside v0.3? Shared calendar fixes apply. |
| `lexical` | What does the revised keyword ranking add to the strict baseline? |
| `no_history` | How does the full new configuration work with independent current sessions only? |
| `complete` | Does giving the writer up to five retrieved earlier turns help, with everything else held fixed? |

The default roles are GPT-6 Luna for writing and distillation, text-embedding-3-small
for retrieval, GPT-4o mini for answering, and a separate GPT-4o mini call for grading.
The grader sees the reference and the answer. Neither enters memory or generation
as an evaluation field. Identical answers share a grade within the same question and repeat.
Writers run once per distinct input and are held fixed for all three repeats.

Read `summary.json`. Report median accuracy, each repeat, gains and losses, by
category and history, raw session counts, partial recovery, invalid grades and
direct answers after invalid briefs. Use `overall.matched.complete_vs_no_history`
for the prior context effect and `overall.matched.lexical_vs_strict` for ranking.
Every eligible question counts. Generation and grading failures score zero.
If an entire writer group fails at the API, the run stops for inspection.

Repeat the same command after an interruption. Completed response records,
including recorded failures, replay from `private.sqlite3`. The journal also
contains prompts, source bundles, memory banks and model receipts. A crash between
remote delivery and a local commit can require another call. Changes to code,
inputs, prompts, models or protocol require a new run directory.

Once the implementation and comparisons are frozen, use `--split reserved` and
`--out data/locomo-v03-reserved` for the remaining 904 questions. Previously
inspected histories are marked reserved for this comparison only. Use `--split all`
with a fresh directory if running all 1,540 together. Leave BEAM and LongMemEval alone
until the LoCoMo scores and regressions have been reviewed.

## Historical instructions for the 0.2 statement study

This folder implements the user's requested memory upgrade. Preserve the earlier
research baseline and evaluate the actual delivered path before changing its design.
It is a standalone package, not a claim of bit-exact reproduction of the unavailable
internal `pdca-1 @ 0b8a885` checkout.

### Earlier experiment with source-backed statement annotations

The version 0.2.0 update is ready for a narrow paired test. Do this comparison before
adding another memory mechanism. It preserves speech acts, conditions, scope,
attribution and needed antecedents from the existing Luna extraction. There is no
new state engine, learned selector, decomposition stage or additional generation.

Run in this folder with the existing saved OpenRouter key:

```bash
python -m pip install -e .
python -m unittest discover -s tests -q
python -m mnemo_luna --config configs/openrouter.json compare \
  --panel examples/semantic_panel.json --out data/statement-smoke \
  --repeats 3 --no-distill
```

The runner uses a new isolated database, one shared extraction per session, one
retrieved bundle per question, and counterbalanced control/treatment readers.
Inspect the extracted semantics, `annotation_presence` counts, original quotes,
returned model IDs and failures. The synthetic panel is an operational check, not
an accuracy benchmark. `--prepare-only` validates the plan without network calls.

Then prepare the same strict panel format from the already authorized, frozen
LongMemEval and BEAM source-conversation splits; preserve their original questions
and evaluation protocols. Grade both arms with the same independent judge and
populate `grades.template.json` separately. Do not put gold answers, evidence labels
or benchmark ability labels into runtime inputs. Use `score --run RUN_DIR --grades
GRADES_FILE` to enforce the full planned row set and rubric criteria.

First compare the direct reader path. Test `--distill` separately: both arms retain
the same basic fact scaffold and original sources, while the new labels can affect
both Luna's brief and the mini reader. Keep paired gains/losses and repeat medians,
and verify on untouched histories before making a generalization claim. This is a
rendering ablation on shared new memories, not the old-vs-new writer comparison.
Read [PAIRED_EVALUATION.md](docs/PAIRED_EVALUATION.md) for the format and scoring.

## Intended system

- Write each session with **one `openai/gpt-6-luna` extraction request** through OpenRouter.
- Preserve raw sources, exact citations, entities, event grouping, event/report dates,
  status, negatives, quantities and explicit sourced relations.
- Generate no automatic category-based update cards. Do not overwrite old facts merely
  because another fact appears later or uses a similar name.
- Retrieve with the original question, hybrid BM25/dense ranking and explicit source
  recovery. No generative decomposer, reranker, classifier or per-item verifier.
- Answer with **`openai/gpt-4o-mini`**. The supplied config first produces an optional
  **Luna evidence brief**; `--no-distill` uses one answer generation instead.
- In the distillation path, original retrieved sources accompany the brief. This is
  deliberately different from the old brief-only reader path.

The default JSON enables distillation; bare Python `Config()` disables it. Embeddings
default to OpenRouter `openai/text-embedding-3-small` because the private BGE endpoint
was unavailable. Record any encoder change explicitly; do not imply parity with the
old BGE campaigns. A BGE override and BM25-only configuration are documented in README.

## 1. Inspect and verify the delivered implementation

Read README.md, docs/SCHEMA.md, configs/openrouter.json and the relevant implementation
and tests. Run from this folder:

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
python -m mnemo_luna demo --offline
```

The offline fixture is not a model benchmark. Do not copy its expected answer into
an inference prompt or use its success as evidence of extraction quality.

## 2. Verify the live model path on synthetic data

Use the existing authorized key source. The client checks `OPENROUTER_API_KEY`, an
explicit/configured key-file path, then `~/.config/openrouter/api_key` for OpenRouter.
Never print or commit key contents. `--config` precedes the subcommand.

```bash
python -m mnemo_luna --config configs/openrouter.json doctor
python -m mnemo_luna --config configs/openrouter.json doctor --live \
  --roles extractor distiller reader
python -m mnemo_luna --config configs/openrouter.json demo --live
python -m mnemo_luna --config configs/openrouter.json demo --live --no-distill
```

Verify requested/returned model receipts, complete finish reasons, structural source
validation, explicit call counts and embedding dimensions. The demo uses an in-memory
store. Unknown model aliases, empty content, malformed JSON and unavailable embeddings
are operational failures to resolve explicitly, not reasons to silently replace a model.
Do not label a successful alias response as immutable checkpoint verification.

## 3. Make the first real comparison controlled

The initial implementation task does not itself launch a large benchmark campaign.
For the next authorized evaluation, reuse the current frozen source-group split and
reader/judge protocol where available; keep inspected discovery cases distinct from
unseen confirmation. First run a small development panel to establish that the full
path operates correctly, then compare the frozen finalists.

Start with a matched-reader comparison of:

| Arm | Memory/evidence | Reader |
|---|---|---|
| Existing incumbent | Its documented frozen evidence path | GPT-4o mini |
| New direct path | New extraction + deterministic organized evidence | Same GPT-4o mini |
| New distill path | Same new extraction/retrieval + Luna brief and original sources | Same GPT-4o mini |

This comparison evaluates whole paths. To attribute a gain to one component, hold
the extracted memories, retrieval results or reader prompt fixed as appropriate for
that ablation. Do not attribute simultaneous writer/encoder/renderer changes to the
removal of update cards alone. Use separate stores for different extraction identities.

Record model role configuration, configured revisions, prompt/schema hashes, source
provenance, report-date cutoffs, encoder identity and requested/returned model IDs.
Inspect a few structural outputs before the full run: real quotations, explicit
time-anchor decisions, distinct events and plans, source speaker versus fact subject,
and quantities that differ from the number of source lines.

For relative dates in nested historical quotations, require the `unknown` anchor
unless the current report date is genuinely the source anchor. Valid citations alone
do not establish that the extracted anchor or relationship is semantically correct.

## 4. Keep measurement and claims honest

- Never send gold answers, evidence labels, benchmark ability labels, grades or future
  sessions into extraction or inference. Only original conversation fields cross the
  normalizer boundary. A knowledge cutoff uses report time, not the described event time.
- Use the same frozen independent judge for compared answers. Keep the historical
  82.79, 87.66 and 89.9 results separate; they are different protocols and pipelines.
- Include every planned question and extraction failure. Invalid output is a failure,
  not an implicit correct abstention. Keep failed rows when calculating denominators.
- Report paired fixes and regressions, repeated-grading sensitivity and variation
  across source conversations. Repeating a panel does not create new independent data.
- Separately report retrieval/source coverage, extraction semantics, answer correctness
  and citation validity. A source-ID check is not a semantic verifier, and retrieved
  evidence is not a guarantee of inventory completeness.
- Preserve the requested generation-call architecture. Local validation and embeddings
  are separate operations; an explicit retry is a new attempted request. Do not add a
  model repair/selector stage invisibly to improve a score.
- Optimize verified correctness. Do not introduce token, storage, latency or cost
  objectives unless requested. Disclose unavoidable provider limits rather than
  silently cutting conversations, source evidence or incomplete generations.

## 5. Deliver a reproducible result

Keep private conversations, keys, endpoint configuration, databases and raw API traces
on authorized storage. Commit code changes, synthetic regression fixtures and sanitized
aggregate findings to an isolated branch. Preserve original result files and negative
findings. The sibling Gemma research folders are historical evidence, not scratch space.

For the next measured iteration, write a concise report with the exact hypothesis,
changed component, full denominators, paired outcomes, uncertainties and continuation
commands. State whether the new package improved answer accuracy on the matched panel.
If it did not, keep that result and diagnose the responsible stage before adding more
mechanisms. A passing software test suite or two-question smoke is not an accuracy claim.
