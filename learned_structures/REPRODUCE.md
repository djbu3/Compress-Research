# Reproducing the private study

Start in `learned_structures` on x86-64 Linux. Keep the adjacent directory `../Five_Second_Memory_20261213/five_second_memory` in place. The simulator imports its graph links and name lists. The scorer uses its Qwen tokenizer. These two files sit outside the experiment freeze, so verify them separately.

```bash
sha256sum -c <<'HASHES'
1861b5eb68d318272ea2b871fccd741eb74fca16ecc7d01498e7989677bc7cfb  ../Five_Second_Memory_20261213/five_second_memory/world.py
aeb13307a71acd8fe81861d94ad54ab689df773318809eed3cbe794b4492dae4  ../Five_Second_Memory_20261213/five_second_memory/assets/tokenizer.json
HASHES
```

## Environment

The recorded interpreter was Python 3.12.14 at `$HOME/MEMORY_RESEARCH/.venv/bin/python`. The following setup is for a new environment with Python 3.12, Bash, curl, GNU coreutils and GNU time. Skip installation if using the original environment. Preserve executable permissions on `run` when unpacking.

```bash
venv=$(mktemp -d)
python3.12 -m venv "$venv"
export PYTHON_BIN="$venv/bin/python"
"$PYTHON_BIN" -m pip install --index-url https://download.pytorch.org/whl/cpu torch==2.7.1+cpu
"$PYTHON_BIN" -m pip install numpy==2.2.6 tokenizers==0.21.4 transformers==4.53.3 safetensors==0.8.0 huggingface-hub==0.36.2
```

`./run` sets one CPU thread, Python hash seed zero, local module lookup, disabled tokenizer parallelism and offline Hugging Face access. The scripts rely on assertions. Leave Python optimization off. The tiny models use supervised tensors with no LLM prompts. For pretrained text controls see [checkpoint provenance](textbase/README.md). For the external direction task see [sample construction](transfer/README.md). Only a full scoring replay needs these external caches.

## Short checks without network access

```bash
./run -c 'import freeze; print(freeze.verify())'
./run checks/gate.py
./run checks/learned.py
./run checks/refit.py
./run checks/audit.py
```

The lock checks SHA-256 digests of all 91 local checkpoints, plans, main source files, transfer code and its hash manifests, text baseline Python files, and both protocols. It does not seal analysis programs, timing logs, the runners, results or this report. The printed commit identifies the starting revision for the manifest. The hashes identify the sealed contents.

A separate clean directory with just the main source, runner, three test scripts, ancestor files, one development checkpoint and its corresponding trace reproduced the following checks. Each ran in a separate process with `/usr/bin/time -f '%e elapsed, %U user, %S system, %M KiB' ./run checks/NAME.py`.

| Check | Cold wall seconds | Peak KiB | Observed |
|---|---:|---:|---|
| gate | 0.88 | 150,376 | All four development worlds passed the optimal support, corruption and chronology checks |
| learned | 2.80 | 315,376 | Batch permutation, individual inference and padding passed for three control architectures |
| refit | 3.27 | 337,760 | 18 tensors with 10,911 entries, vocabulary and both training loss series matched exactly |

The last command trained the primary development model once in memory with seed 17, learning rate 0.012, 768 samples and 80 updates per module. It compared every nontiming field in development history 2000, including the state, six updates, programs and per-question traces. Training and checking took 1.014 seconds after imports. This verifies one fit on the original host. CPU and library differences can change bitwise results. The separate audit reads saved synthetic predictions and regenerates their ground truth. None of these checks fits on test data.

To rebuild the main CSV tables and ledger from saved predictions, use the following in an expendable copy. The first script replaces derived tables and `LEDGER.csv`. The second runs an additional artificial-string intervention and writes `tables/local.csv`.

```bash
./run research/scores.py
./run research/local.py
```

## Optional full replay

First populate the external caches if missing. The scripts fetch only public assets and verify hashes. Environment overrides are `TEXT_DENSE_MODEL`, `TEXT_CE_MODEL` and `FEWREL_CACHE`.

```bash
bash textbase/download.sh
bash transfer/fetch.sh
./run transfer/fewrel.py --verify
./run transfer/integrity.py
```

The exact original timed shell arguments, including retired attempts, are in [logs/commands](logs/commands). The [replay helper](checks/replay.sh) condenses the accepted runs. It skips retired runs, multiple smoke tests and command timeouts external to the Python processes. It groups the replications by seed and learning rate. It creates a private temporary sibling layout, keeps the original manifest and refuses to run scoring if the checkpoint hashes differ. Use one of the following routes from the archive root of this study.

```bash
# Fresh development and replication training followed by scoring
scratch=$(bash checks/replay.sh stage)
echo "$scratch"
(
  set -e
  cd "$scratch"
  bash checks/replay.sh fit
  bash checks/replay.sh score
  bash checks/replay.sh summarize
  ./run checks/audit.py
  ./run research/local.py
)
```

The other route uses the saved 91 models and scores only. The synthetic traces can still be audited in this directory. Summarizing the entire ledger requires the development outputs from the first route or the archived study.

```bash
scratch=$(bash checks/replay.sh stage-frozen)
echo "$scratch"
(
  set -e
  cd "$scratch"
  bash checks/replay.sh score
  ./run checks/audit.py
)
```

Reenter the printed directory to resume an interrupted phase. A completed final panel carries a `DONE` marker. Partial panels retain completed gzip files. The contrast phase reruns its seven cheap comparisons when `fit` resumes. Keep results and timings of each replay separate from the original study. Replaying under another runtime may produce a different binary checkpoint even when weights agree. Compare individual tensors with [the refit test](checks/refit.py) and use the saved-model route to score the original weights if the seal fails.

The frozen staging, manifest check and model loader imports passed in a fresh directory. The full command sequence above is provided for independent reproduction. The original research jobs ran once, and the packaging check did not rerun the final panels.

## Offline reports

In the full study directory, after the CSV and local probe commands, the following regenerate the additional diagnostics and reports. The renderer ran under the system Python with markdown-it-py 3.0.0. No browser connection is required.

```bash
./run research/report.py
./run research/explorer.py
python3 research/render.py
```

The exploratory local probe was timed with the following command.

```bash
/usr/bin/time -f 'wall=%e user=%U sys=%S peak_KiB=%M' ./run research/local.py >logs/local.txt 2>&1
```

For additional consistency checks on the original archive run the commands below. The visual check uses Node and a minimal DOM substitute to exercise all 66 view and method combinations. It does not test layout in a full browser.

```bash
./run checks/contrasts.py
node checks/explorer.cjs
```
