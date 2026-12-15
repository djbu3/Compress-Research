# Natural conversation runs

All commands start in `gemma_memory_lab` with the [Python environment](README.md#first-run-on-the-original-dgx-spark) active. Set `LOCOMO` to the authorized LoCoMo JSON, `MODEL` to the receipt-matched E4B folder, and `ROOT` to a new private workspace outside the checkout. Use the existing sibling `mnemo_luna` from this commit. Run each experiment under its own directory.

```bash
umask 077
export PYTHONPATH="$PWD/../mnemo_luna${PYTHONPATH:+:$PYTHONPATH}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export ROOT="$HOME/mnemo-private/locomo-belief-20261215"
mkdir -p "$ROOT"
```

## 1. Choose one source of evidence

**Saved Mnemo v0.3.0 retrieval.** Point `BANK` to an existing complete-arm run directory containing `manifest.json` and `private.sqlite3`. Use one or several matching directories after `--bank`. The exporter opens each database read-only, verifies the plan and evidence, and adds every retrieved original turn once in source-session order. It only uses the stored answer row for linkage. No model request is made.

```bash
P="$ROOT/complete-sources"
python3 -m belief.mnemo --data "$LOCOMO" --bank "$BANK" --out "$P/data"
```

**Fixed brief plus sources.** Use the same banks, same repeat number and a new `P`. The cached Luna brief is verified and included at every cumulative prefix. Step zero already has the complete brief. This measures the effect of exposing additional quotations when the reader already has a summary. These are evidence additions at question time. No historical as-of interpretation is justified.

```bash
P="$ROOT/complete-brief"
python3 -m belief.mnemo --data "$LOCOMO" --bank "$BANK" --repeat 0 \
    --with-brief --out "$P/data"
```

A missing complete-arm record, inconsistent source, repeated conversation or mixed pipeline rejects the export. A missing or invalid brief rejects the fixed-brief experiment. Source-only replay can be run on its own. Both conditions reuse the underlying retrieval, with Gemma as the experimental reader. They do not reproduce an earlier GPT-4o-mini score.

**Raw LoCoMo control.** This route only requires the dataset and the sibling Mnemo code. It runs the v0.3 lexical retrieval and compiler on raw turns and supplied captions at depth 40 with one neighboring turn. It uses no Luna extraction, embedding service, dense retrieval, annotated search targets or distillation. Keep this control separate from the complete-arm results.

```bash
P="$ROOT/raw"
python3 -m belief.raw --data "$LOCOMO" --split all --out "$P/data"
```

Use `--split conv-49` for a single-conversation integration check. Each export includes eligible categories 1–4. There is no automatic substitution for a missing journal.

## 2. Collect hidden states and free answers locally

With `P` set to the chosen run directory, run

```bash
python3 -m belief.collect --model "$MODEL" --device cuda --layers 24 30 36 \
    --inputs "$P/data/inputs.jsonl" --out "$P/traces"
```

The local model answers once per cumulative prefix, including step zero. A second, local view supplies a feature vector for the newest session. The reader sees only the question, retrieved text and an optional fixed brief. Group and row IDs stay outside the prompts. Empty or length-stopped responses remain recorded failures. The generation safeguard defaults to 1,024 new tokens. Input overflow aborts without cutting evidence. Re-run unchanged commands to resume verified per-question captures. Keep all traces, labels, journals and weights private.

## 3. Evaluate with independent Mem0 grades

Define `J` as the original external Mem0 template, with SHA-256 `44fb3d8f7a1f37b2430772cf90518a32172e4056b7a0dec085402763fd179b9f`. The bundled `mem0_from_handoff.txt` has a different digest. The first command only verifies the plan and counts distinct requests.

```bash
python3 -m belief.grade --data "$P/data" --traces "$P/traces" \
    --template "$J" --out "$P/grades"
```

The next command is optional and paid. Use it only with authorization for this data. It sends the question, reference and generated answer to `openai/gpt-4o-mini` via OpenRouter using the existing Mnemo credential resolution. Duplicate answers within a question share a grade. The model alias is unpinned. An interrupted run resumes with its original requests and preserves completed failures, including judge transport errors and invalid responses.

```bash
python3 -m belief.grade --data "$P/data" --traces "$P/traces" \
    --template "$J" --out "$P/grades" --live
python3 -m belief.train --data "$P/data" --traces "$P/traces" \
    --grades "$P/grades/grades.jsonl" --audit-only --out "$P/audit"
```

Each earlier answer is matched against the same final benchmark reference. These labels measure progress toward the eventual answer. The correct historical value at each prefix may be unknown. The warranted-change head is disabled for this panel.

## 4. Fit only with disjoint source groups and complete labels

```bash
python3 -m belief.train --data "$P/data" --traces "$P/traces" \
    --grades "$P/grades/grades.jsonl" --layer 30 --out "$P/layer30"
python3 -m belief.apply --inputs "$P/data/inputs.jsonl" --traces "$P/traces" \
    --trained "$P/layer30" --test-only --out "$P/selected.jsonl"
```

The fixed split is conv-41, 43 and 47 for training, conv-49 for validation, and conv-26, 30, 42, 44, 48 and 50 for testing. All prior LoCoMo inspection makes this retrospective. Report the actual included groups. A single conversation can be audited. Fitting needs all three partitions, and failed prefixes or grades prevent fitting. In an audit, failures score zero and stay visible. Do not drop questions or fill gaps with a different method. Preserve the first run if conducting a separate repeat.

## Optional speaker-attribution diagnostic

```bash
python3 -m belief.pairs --data "$LOCOMO" --out "$ROOT/review"
```

The private `review.jsonl` joins a standard question and a name-swapped question with the same annotated evidence. A person must check both questions against the excerpts. Set `verdict` to `approve` only for a clear contrast and set `labels` in displayed order to `["supported","unsupported"]` or its reverse. Mark ambiguous cases `exclude`. Leave undecided pairs pending. Retain all review rows and do not alter the text. Export approved pairs with

```bash
P="$ROOT/pairs"
python3 -m belief.pairs --data "$LOCOMO" --review "$ROOT/review/review.jsonl" --out "$P/data"
python3 -m belief.collect --model "$MODEL" --inputs "$P/data/inputs.jsonl" --out "$P/traces"
python3 -m belief.train --data "$P/data" --traces "$P/traces" --out "$P/audit" --audit-only
```

This diagnostic uses oracle excerpts and manually approved binary final labels. It measures answerability under controlled evidence. To fit across the required partitions, repeat the train command in a new output directory without `--audit-only`. `native_both_correct` measures Gemma. The probe ranks the two questions via `P(supported)` derived from its correctness forecast and Gemma's binary decision. Ties get half credit. No transition or repair claims are made for this diagnostic.
