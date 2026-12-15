# Reproduce and challenge the archive

Use Linux with CPython 3.12.14. Run these blocks in the same Bash shell. The offline tests and scorers need no API access. Never run Python with -O. All checks rely on active assertions. A matching archive revision is required because the manifest verifies the entire lab tree. Keep subsequent work in a separate checkout.

## 1. Git-only verification

```bash
umask 077
git clone --filter=blob:none --sparse --single-branch \
  --branch research/gemma4b-memory-lab-20261214 \
  https://github.com/djbu3/Compress-Research.git memory-replay
cd memory-replay
git sparse-checkout set gemma_memory_lab
git rev-parse HEAD
cd gemma_memory_lab
export LAB="$PWD" SRC="$PWD/spark_e4b" ARCH="$PWD/campaign_archive"
export PYTHONPATH="$LAB:$SRC" OPENBLAS_NUM_THREADS=1
uv venv --python 3.12.14 .venv
uv pip install --python .venv/bin/python numpy==2.5.5 duckdb==1.4.4
source .venv/bin/activate
python "$ARCH/tools/manifest.py" --history
python -m unittest discover -s tests -q
python -m unittest -q test_study test_mechanism test_interventions test_transfer \
  test_reliability test_natural test_latent test_response test_external
python "$ARCH/tools/audit_scores.py"
python "$ARCH/tools/replay.py"
```

The history check can cause Git to fetch the five original blobs from a partial clone. Omit --history for a fully offline checkout without the original objects. Expected results are 141 lab tests and 45 Spark tests, 186 paired cells and 50 Git replay checks. [Git check list](index/replay_git.json) identifies the reports. The leaderboard rendering uses the committed aggregate files. The independent paired audit separately reconstructs controls, primary and sensitivity grades, fixes, losses, intervals and denominators from de-identified rows for the covered tables. The synthetic analysis rebuilds scores from saved responses and synthetic states. The two choice-training checks compare persisted summaries. No new model calls occur.

To inspect original controlled prompts or tensors, extract all bundles in one **empty** directory. No pickle is needed. The worker folder includes historical helper scripts that can submit jobs when run intentionally.

```bash
export VIEW="$(mktemp -d)"
PYTHONPATH="$ARCH/tools:$PYTHONPATH" python -c 'import os,pathlib,replay; replay.unpack(pathlib.Path(os.environ["VIEW"]))'
(cd "$VIEW" && python "$SRC/operation_score.py" g)
(cd "$VIEW" && python "$SRC/latent_score.py")
```

## 2. Authorized restricted replay

See [AVAILABILITY](AVAILABILITY.md) for authorization and the recorded package hash. Work on a private filesystem with enough room for the restore and scratch copy. Keep the originals immutable. Use the account's own copy of the package or its approved equivalent.

```bash
export STORE="$HOME/.local/share/gemma-memory-archive/20261214-a497edf"
export RESTORE="$(mktemp -d)"
printf '6931b497ecf957c770e9390caefd1624feb7b5e26a3529842d43749f43dbe93a  %s\n' \
  "$STORE/private.tar.gz" | sha256sum --check -
tar -xzf "$STORE/private.tar.gz" -C "$RESTORE"
export RAW="$RESTORE/raw"
python "$ARCH/tools/manifest.py" --private "$RESTORE" --backup "$STORE/private.tar.gz"
python "$ARCH/tools/replay.py" --private "$RESTORE" --record "$RESTORE/report-checks.json"
cmp "$RESTORE/report-checks.json" "$ARCH/index/replay_restricted.json"
```

The full replay checks 107 outputs including the 50 Git checks. It copies the restored run to a temporary directory, uses study code from the checkout, and resolves the source data and banks read-only by path. It removes each report under test from the working location before invoking its generator. Downstream steps use byte-identical reference formatting. Of the 107 outputs, 104 matched byte for byte, operation_g.json matched as parsed JSON and the two choice summaries matched the recorded training receipts. The original runtime and checkpoint receipts are verified separately. Floating-point libraries, device kernels and provider revisions can affect reproduction. Do not relabel a newly generated grade as a replay.

To regenerate the first audit from original source files, still from the lab directory, run

```bash
export OUT="$(mktemp -d)"
bash runs/access-20261214/replay.sh
python -m gemma_memory_lab.diagnostics --format locomo \
  --data "$RAW/locomo/locomo10.json" --split "$OUT/locomo/split.json" \
  --partition holdout --linked --out "$OUT/locomo/reserved.json"
python "$ARCH/tools/check_sources.py" --private "$RESTORE" --regenerated "$OUT"
```

These compare 13 regenerated files against 15 original result sets, since two final files duplicated the rerank rows. Hashes of older code manifests differ across revisions. The [first audit](../runs/access-20261214/NEXT.md) gives the historical freeze for those checks. The [16-case annotation script](../runs/access-20261214/panel.py) is for private review only and prints source text. Use LO set to the original LoCoMo file and RUN set to the restored access run.

## 3. Check actual hardware and retrieve model distributions

On the authorized Spark, run the [read-only inventory script](tools/spark_inventory.py) with Python 3, redirecting stdout to a private JSONL file. Copy only that checksum inventory back by the approved channel. On the lab host pass its file path with `python "$ARCH/tools/manifest.py" --host "$INVENTORY"`. This checks all 1,051 historical paths, including the two model downloads, caches, reader, judge and original outputs. Any changes are reported as inventory drift. The creator can additionally compare the original WSL banks and runs via `python "$ARCH/tools/check_sources.py" --live-raw "$RAW"` from the original worktree.

For an authorized fresh download on another GPU host, install the Hugging Face client in a separate environment and use the [model register](MODELS.md). The following commands assume a private study directory with the study scripts and receipts copied from spark_e4b. The first two calls request exactly the receipt filenames. The judge launcher expects the default cache path.

```bash
export READER_MODEL="$PWD/reader-model"
python3 - <<'PY'
import json, os
from huggingface_hub import snapshot_download
for receipt, folder in [("receipt.json","model"),("reader_receipt.json",os.environ["READER_MODEL"])]:
    r=json.load(open(receipt))
    snapshot_download(r["model"],revision=r["revision"],allow_patterns=list(r["hashes"]),local_dir=folder)
snapshot_download("nvidia/Qwen3.8-27B-NVFP4",revision="482ca0f3832238542f8f5295dde86b5f22711d80")
PY
python3 check_runtime.py model
python3 verify.py model google/gemma-4-E4B-it 4ecc2ba63bcac23ba4a767fc87025b1450f84c9c
python3 verify.py "$READER_MODEL" Qwen/Qwen3-4B-Instruct-2507-FP8 8591804019c8b22094c3b5b4454e0edc05dffc98
docker pull vllm/vllm-openai@sha256:4a2f33a884222f7049b983263ad9976f89452bb81affecf5b67d89ad35c1bc31
```

Compare the returned file digests to the pinned receipts. The judge file hashes are in manifest rows with origin judge. The original launcher selects the local image ID in [runtime.json](../runs/e4b-spark-20261214/runtime.json). Verify the pulled image ID before launching. The archive checked the already installed Spark files. Fresh network downloads and GPU inference were not repeated during archival.

## 4. Reproduce generation, training and intervention experiments

The authoritative command sequence is [NEXT.md](../runs/e4b-spark-20261214/NEXT.md). Its lab setup assumes a fresh directory without the prepared data or banks. Supply the four verified raw files. Run the source preparation, model workers, evaluation and later blocks **in order**. The example local package installs there assume a populated cache. Section 1 above works from a clean installation. Use separate private directories for historical replay and every new run. The actual original worker variants are under workers/host and workers/spark in the archive.

1. [Source preparation](../runs/e4b-spark-20261214/NEXT.md#source-preparation-on-the-lab-host) creates the private memories, panels and blinded requests. Use only job files for inference. Never stage targets, occurrence labels, rubrics or score tables with readers.
2. [Inference and judging](../runs/e4b-spark-20261214/NEXT.md#inference-and-judging-on-the-dgx) and [confirmation](../runs/e4b-spark-20261214/NEXT.md#confirmation-and-fixed-reader) specify worker startup and the switch to guarded decoding. The host generates evaluation requests separately. A worker skips existing completed files. Do not copy stale STOP files, completed results or the intermediate folder into a fresh queue. Match the worker digest in the ledger.
3. [Choice training](../runs/e4b-spark-20261214/NEXT.md#supervised-choice-experiment), [event training](../runs/e4b-spark-20261214/NEXT.md#complementary-binary-supervision) and [readout training](../runs/e4b-spark-20261214/NEXT.md#selecting-among-responses-from-the-same-model) use different label orders and supervised roles. Supply original adapters only for inference. New training needs empty output directories. Compare the resulting receipts and record any divergence.
4. [Luna](../runs/e4b-spark-20261214/NEXT.md#parallel-openrouter-screens) uses only generated prompts and the user's locally saved credential. A live repeat requires separate API authorization, a READY check and matching model and provider. A new run may differ because the provider exposes no immutable revision. The bundles suffice for analysis.
5. [Activation experiments](../runs/e4b-spark-20261214/NEXT.md#semantic-probes-and-activation-interventions) require the original token hashes and the derived loader. [External assessment](../runs/e4b-spark-20261214/NEXT.md#prospective-transfer-to-new-beam-conversations) and [post-test training](../runs/e4b-spark-20261214/NEXT.md#post-test-training-and-calibration-checks) must remain separate. Only the original predeclared external comparison was prospective.

The archive added an option to return per-row follow-up decisions and scoped synthetic input validation to its two generators. Natural validation still checks all five inputs. The original code and reports before those changes remain at a497edf. [Reconstruction tools](tools/) write to the archive paths when rebuilding payloads or indexes. Use them solely on a separate maintenance branch. Normal replay needs only the read paths above.
