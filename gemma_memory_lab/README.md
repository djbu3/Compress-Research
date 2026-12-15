# Gemma 4B Memory Lab

> **Campaign handoff, 15 December 2026.** Start with the [archive](campaign_archive/README.md),
> [successor instructions](campaign_archive/ASTRA_CONTINUE.md) and
> [replay checks](campaign_archive/REPRODUCE.md). The completed Spark work used public
> Gemma 4 E4B IT. The original mnemo/DPO assignment below is historical. Its access
> requirements were withdrawn and its scores are outside the Spark comparisons.

The [Spark study](runs/e4b-spark-20261214/RESULTS.md) reports live Gemma 4 E4B
answer correctness, replicated tests and the current recommendations. See the
[paired leaderboard](runs/e4b-spark-20261214/LEADERBOARD.md), the
[mechanism experiments](runs/e4b-spark-20261214/DISCOVERY.md) and
[reproduction commands](runs/e4b-spark-20261214/NEXT.md). The earlier
[source audit](runs/access-20261214/RESULTS.md) documents the data preparation
that preceded access to the public checkpoint on the DGX.

**Runnable research code for Astra to improve memory QA with Gemma 4B/E4B.**
The objective is verified answer correctness. No cost, latency, context-budget or
efficiency penalty is part of the search objective.

Start with [Astra's assignment](ASTRA_START_HERE.md) and [evaluation protocol](docs/PROTOCOL.md).
This is a new implementation informed by the user's handoff, not a verbatim or
bit-exact recreation of the internal mnemo repository. The sanitized received code
and narrative are retained in [reference/received_handoff.md](reference/received_handoff.md).
Actual 4B checkpoint weights, benchmark banks and private endpoints stay on the user's
machines. The original starter kit had no live benchmark scores. The linked Spark study records the subsequent runs.

## What runs

| Component | Implemented behavior |
|---|---|
| Existing-bank experiments | Reads campaign questions.json and matching *_bank.json files |
| Source adapters | Local LoCoMo and LongMemEval conversion, with supplied captions preserved |
| Memory writer | Raw source bank or Gemma-extracted claims with exact source links and failure reports |
| Retrieval | Dense, Unicode BM25, or explicitly selected RRF, with content/encoder-bound caches |
| Harnesses | Direct evidence, brief, q0 decomposition, combined brief+source, evidence ledger |
| Semantic controls | Update-card removal ablation, precision-preserving temporal annotations, source expansion |
| Ledger | Exact source-quote validation, separate model semantic check, count/sum/lookup/timeline operations |
| Evaluation | Independent binary/rubric judge, complete denominators, paired source-group comparisons |
| Research runner | Frozen manifests, resume identity checks, source-group splits, repeated experiment matrix |

The model verifier is fallible. Exact quotations do not prove truth or completeness.
The ledger is an experimental arm and must earn its place through matched evaluation.

## Install and local tests

Python 3.10+ and NumPy are sufficient. From this folder:

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
python -m gemma_memory_lab --help
```

The tests run without a GPU or external API. They establish code behavior only.

## Configure the actual models

Copy configs/gemma4b.example.json to a private local config and fill the environment
variables listed in .env.example. Use the actual served model IDs. No guessed 4B
model identifier or private endpoint is shipped. The template includes separate
entries for Round 1, its 4B base/SFT comparator, a fixed reader, a separate judge and BGE.
Replace revision="unverified" with a documented checkpoint/model identity after
checking the local service. Pin API model revisions where the provider supports it.

```bash
cp configs/gemma4b.example.json configs/local.json
python -m gemma_memory_lab doctor --config configs/local.json \
  --models gemma4b_round1 reader judge embedder
python -m gemma_memory_lab doctor --config configs/local.json \
  --models gemma4b_round1 reader judge embedder --live
```

The client bypasses proxy environment variables. Configure trust and networking in
the actual serving environment. It uses JSON object responses directly for extraction
and fails on empty/reasoning-only/truncated outputs. It imposes no generation cap by
default. Any unavoidable serving limit must be disclosed and fixed across a comparison.

## Run on the existing campaign banks

Set shell variables to local data paths, without committing those files:

For a paired comparison with stored answers, first document the original reader
and source manifest in the private config as described in [NEXT.md](runs/access-20261214/NEXT.md).
Rejudging alone is allowed without that declaration. All scored roles need pinned revisions.

```bash
python -m gemma_memory_lab split --questions "$QUESTIONS" \
  --out runs/split.json --provenance retrospective
python -m gemma_memory_lab run --config configs/local.json \
  --questions "$QUESTIONS" --banks "$BANKS" --out runs/stored-baseline \
  --variant stored_campaign --core gemma4b_round1 --reader reader \
  --split runs/split.json --partition dev
python -m gemma_memory_lab run --config configs/local.json \
  --questions "$QUESTIONS" --banks "$BANKS" --out runs/round1-brief \
  --variant brief --core gemma4b_round1 --reader reader \
  --split runs/split.json --partition dev --baseline runs/stored-baseline/rows.jsonl
```

Stored campaign answers are evaluator-only. Their original scores are never reused
as matched-judge labels. The baseline command rejudges them using the current frozen
protocol, with no candidate inference call. Use the original local campaign runner
to reproduce its historical generation path exactly.

## Compare harnesses and checkpoints

After all selected models and source groups are verified:

```bash
python -m gemma_memory_lab campaign --config configs/local.json \
  --questions "$QUESTIONS" --banks "$BANKS" --split runs/split.json \
  --partition dev --out runs/campaign-01 --repeats 3
python -m gemma_memory_lab compare \
  --candidate runs/campaign-01/round1_ledger_fixed_reader/repeat-1 \
  --baseline runs/campaign-01/round1_brief_fixed_reader/repeat-1 \
  --out runs/paired.json
```

Resume with the same command and `--resume`. Changed code, questions, banks, model
identities, judge, prompts or settings require a new output directory. Recorded error
rows remain errors; resume does not silently reroll failures until they succeed.
Repair a systemic fault, document the invalid run, and run a fresh matched comparison.

`leaderboard.json` ranks completed valid cells separately for each reader.
The default menu uses historical banks. Use `build-bank --link` and
`campaign --menu configs/source_arms.json` for the dialogue-link and answer
review comparisons on new source banks. Holdout campaigns require `--finalist ID`.

## Build a new memory bank from source conversations

```bash
python -m gemma_memory_lab prepare --format locomo --data "$LOCOMO_JSON" --out data/locomo
python -m gemma_memory_lab build-bank --config configs/local.json \
  --sessions data/locomo/sessions.json --mode raw --out banks/locomo-raw
python -m gemma_memory_lab build-bank --config configs/local.json \
  --sessions data/locomo/sessions.json --mode extract --model gemma4b_round1 \
  --out banks/locomo-round1
```

Use `--format longmemeval` for that dataset. It groups identical shared source sessions
conservatively, including filler. If that connects the entire dataset into one group,
construct an audited fresh source-disjoint panel instead of weakening the split check.
The normalized source JSON may also be supplied directly for new personal conversations.
Memory writing never receives benchmark QA or has_answer labels.

## Output files

- manifest.json: exact computation/data/evaluation identities and planned qids.
- rows.jsonl: every planned answer or failure, retrieval IDs, source ledger, model calls and judgment.
- summary.json: full denominator, operational score, successful-subset score, validity and paired changes.
- campaign_plan.json / leaderboard.json: frozen experiment menu, repeats and measured ordering.
- build_manifest.json: writer provenance, extraction failures, source retention and model traces.

Run artifacts can contain private data and are ignored by Git. Publish sanitized
aggregates and reproducible code. See [known failure hypotheses](docs/KNOWN_FAILURES.md),
[training instructions](docs/TRAINING.md), and [provenance](docs/PROVENANCE.md).
