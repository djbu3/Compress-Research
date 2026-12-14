# Reproduction and recovery

Run from the gemma_memory_lab directory on branch
`research/gemma4b-memory-lab-20261214`. Keep local configs, data, receipts and
traces private. The original branch tip inspected was 45c4c7f. The
[results](RESULTS.md) and [log](RESEARCH_LOG.md) distinguish the historical
campaign, the new source audit, and the unexecuted live comparison.

## Reproduce the completed work

The local environment used CPython 3.12.14 and NumPy 2.5.5. These commands
expect the same locally cached runtime and the authorized source files.
Use a fresh output directory. RAW may point to another copy with the same hashes.

```bash
umask 077
uv venv --offline --python 3.12 .venv
uv pip install --offline numpy==2.5.5
source .venv/bin/activate
python -m unittest discover -s tests -v
export RAW="$HOME/MEMORY_RESEARCH/.local/sources"
export OUT=runs/reproduction-01
bash runs/access-20261214/replay.sh
python tools/audit_sources.py --candidate "$OUT/locomo/sessions.json" --split "$OUT/locomo/split.json"
python -m gemma_memory_lab.diagnostics --format locomo --data "$RAW/locomo/locomo10.json" \
  --split "$OUT/locomo/split.json" --partition holdout --linked --out "$OUT/locomo/reserved.json"
```

[replay.sh](replay.sh) runs the source-only commands and checks identical counts on
every development qid across the repeated arms. The original live preflight used
the doctor invocation below. No remote calls were possible. The reserved
diagnostic used commit 262e6f2. Use that revision for a byte-identical package
hash comparison with [freeze.json](freeze.json). The research branch changed afterward. The final script normalizes output names for a fresh replay.

| Source file | SHA-256 |
|---|---|
| locomo/locomo10.json | 79fa87e90f04081343b8c8debecb80a9a6842b76a7aa537dc9fdf651ea698ff4 |
| longmemeval-s/longmemeval_s_cleaned.json | d6f21ea9d60a0d56f34a05b609c79c88a451d2ae03597821ea3d5a9678c3a442 |
| beam/chat.json | ea71efd5dcc13f7366d3737b45d532eadb3d1497f3d6f23d1fa1c4004d5ffdf2 |
| beam/probes.json | 047398ff1497674b11585e7b4829c3d64d2d5e63f7f3572c826b73ca1faaf898 |

The original private split files under runs/access-20261214 are split.json,
lme-asof-dev.json and beam-asof-dev.json. The original prepared directories are
data/locomo, data/lme-asof and data/beam. The linked banks are banks/lo-linked,
banks/lme-linked and banks/beam-linked. Avoid the interrupted derived copy. The
publicly reproducible inputs are identified above. Never commit source content.

## Resolve access before model work

The reported APEX SSH alias failed name resolution, even outside the sandbox.
No matching mount, checkout, checkpoint, adapter, local endpoint configuration
or exported campaign was found. The accessible DGX had no matching model or
checkout. The handoff's 31B endpoint cannot identify the requested model.
All names in this section are **unverified leads**. The required input is the
existing authorized SSH configuration or workspace mount and private role settings.

* Locate sample_test_work and the pdca_code checkout, reported pdca-1 at
  0b8a885. Read its AGENTS.md, record the full commit, local changes, code and
  prompt hashes. The private canonical repository was reported to have no remote.
* In the experiment workspace look for joint_test_dpo/api/2026-11-17_171338_chunks_cec1eaf3/pools,
  2026-11-23_1521_lme_raw_rebuild/banks and joint_test_dpo_beam1m/api/*/pools.
  Recover the corresponding questions, run manifests, reader records, source
  conversations and build settings. Reconcile every ID and all exclusions.
* Follow the DPO completion, adapter base path and merge records back to the
  coworker SFT comparator. The eval_dpo reference is a lead. No base ID or
  revision was established here. Review any custom loader for the extra KV file.

On the model host, after locating the actual roots, set APEX_WORKSPACE and SFT.
The following commands have **not** been run on a real checkpoint.

```bash
umask 077
mkdir -p runs/private
export DPO="$APEX_WORKSPACE/experiments/2026-11-13_luna_harness_test/runs/2026-11-17_dpo_run/epoch1/checkpoint/model"
python tools/checkpoint_pair.py --round1 "$DPO" --base "$SFT" --out runs/private/pair.json
```

The inventory hashes model metadata and files, checks the shard map and tensor
boundaries, and compares dimensions. It cannot prove lineage or the bytes loaded
by a server. Verify E4B architecture and provenance against the actual SFT and
training records. Compare tokenizer contents and rendered chat messages with the
server's loaded configuration. Verify model root, revisions, template overrides,
thinking behavior and final stop conditions on the serving host. Keep this
receipt private. Use the reviewed revision digests in configs/local.json. Pin
the fixed reader, independent judge and BGE too. Never use a model alias alone.

Create private .env and configs/local.json from the examples if absent. Export
only trusted shell assignments. Keep endpoints and credentials out of Git.

```bash
set -a
source .env
set +a
python -m gemma_memory_lab doctor --config configs/local.json \
  --models gemma4b_round1 gemma4b_base reader judge embedder --live
```

The Gemma probes require the listed alias, matching returned identifier,
plain READY, valid JSON and nonempty, completed output. An exposed reasoning
field is flagged. A successful probe cannot establish accuracy or internal
thinking behavior by itself.

## Matched QA commands after access is restored

Use a new private directory per benchmark. Set QUESTIONS, BANKS and SPLIT to
the actual exported panel, with its independently audited source grouping.
Confirm the bank is as of each question. Raw answers must never reach inference.
For pairing only, set the private config's stored_generation object with
reader_model, reader_revision and source_manifest_sha256 from the historical
generation record. Audit that record against the original reader. The command
checks the declaration and digest format. It cannot authenticate the declaration.
If the reader differs or is unknown, keep the rejudgment descriptive and obtain
a fresh canonical incumbent under the exact reader required for each track.

```bash
export LIVE=runs/private/benchmark-01
python -m gemma_memory_lab run --config configs/local.json --questions "$QUESTIONS" \
  --banks "$BANKS" --split "$SPLIT" --partition dev --variant stored_campaign \
  --core gemma4b_round1 --reader reader --out "$LIVE/stored"
python -m gemma_memory_lab run --config configs/local.json --questions "$QUESTIONS" \
  --banks "$BANKS" --split "$SPLIT" --partition dev --variant brief --core gemma4b_round1 \
  --reader reader --baseline "$LIVE/stored/rows.jsonl" --out "$LIVE/fresh-brief"
python -m gemma_memory_lab campaign --config configs/local.json --questions "$QUESTIONS" \
  --banks "$BANKS" --split "$SPLIT" --partition dev --repeats 3 --out "$LIVE/historical-bank"
```

The kit's fresh brief is a comparator. Reproduce the incumbent with the actual
canonical code before claiming equivalence. Use the same pinned judge and prompt
hash for every arm, including regenerated canonical answers. The combined
template digest in this checkout is
`d362ef42baad712acfc784ebcadd69d9e462393f24b4e86a20a934817f3d9f1c`.
This identifies only the bundled templates. No judge revision was verified. Run the historic
card-removal and time ablations on identical frozen candidates. Compare verified
sources with and without event organization only on labelled offline diagnostics.
Trace each failure through source, bank, retrieval, brief and answer, including
unchanged correct controls. Keep structural linkage separate from semantic review.

For new memory construction, select one prepared development panel at a time.
The example uses the LoCoMo replay. The same commands apply to longmemeval and
beam. Retain the same reader in every paired cell. The all-Gemma menu uses Round 1
for reading and the named Gemma checkpoint for generative core work. The raw
writer and BM25 have no generative roles. Compare extractors on separately built
banks with all read roles held fixed.

```bash
export PANEL="$OUT/locomo"
for writer in raw gemma4b_round1 gemma4b_base; do
  settings=(--mode raw)
  if [ "$writer" != raw ]; then settings=(--mode extract --model "$writer"); fi
  python -m gemma_memory_lab build-bank --config configs/local.json --link \
    --sessions "$PANEL/sessions.json" "${settings[@]}" --out "$LIVE/$writer-bank" || exit 1
  python -m gemma_memory_lab campaign --config configs/local.json --menu configs/source_arms.json \
    --questions "$PANEL/questions.json" --banks "$LIVE/$writer-bank" \
    --split "$PANEL/split.json" --partition dev --out "$LIVE/$writer" --repeats 3 || exit 1
  for track in fixed_reader all_gemma4b; do
    for rep in 1 2 3; do
      python -m gemma_memory_lab compare \
        --baseline "$LIVE/$writer/direct_${track}/repeat-$rep" \
        --candidate "$LIVE/$writer/linked_direct_${track}/repeat-$rep" \
        --out "$LIVE/$writer/links-${track}-$rep.json"
    done
  done
done
```

No training or model-role upgrade is justified by the ID audit. First measure
whether the actual reader is rescued by sufficient evidence. If so, work on
coverage and binding. Otherwise isolate the failed generation role. Save all
losses, failure denominators and independent reviews.

Before confirmation freeze one candidate per track with its incumbent and
settings. Exclude previously inspected histories and audit the training sources.
For normalized histories run the following additional overlap check.

```bash
python tools/audit_sources.py --candidate "$UNINSPECTED_SESSIONS" \
  --reference "$DEVELOPMENT_SESSIONS" "$TRAINING_SESSIONS"
```

Zero exact overlap cannot rule out partial reuse or establish lack of exposure.
Check lineage independently. Apply the frozen approach and matched incumbent
once on fresh data. Do not use the original retrospective partition for this claim.
