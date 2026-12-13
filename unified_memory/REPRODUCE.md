# Reproducing Study 10

Work inside unified_memory in a disposable copy of the private branch or its extracted ZIP. Preserve the original timing measurements. The ZIP includes four sibling files needed for the inherited prompt, tokenizer, license and model manifest. All local replay steps are offline and cost no additional inference. Human and AI reviews are fixed input data. Keep assertions enabled.

## Recorded output replay

Original CPython 3.12.14, NumPy 2.2.6 and tokenizers 0.21.4, Linux x86-64 with libbrotlienc.so.1 and libbrotlidec.so.1. Use an interpreter with markdown-it-py 3.0.0 as python3 for the report. The system version was 3.14.4. Set PYTHON_BIN to the first interpreter if different from the default in [run](run). The pinned model and tokenizer assets correspond to the sibling manifest. In the study directory run

```bash
chmod +x run
bash replay.sh
```

[replay.sh](replay.sh) checks original SHA-256s first. It then rebuilds requests, evidence keys, all contexts, masks and follow-ups from the supplied prefixes, stored packets, recorded rankings and fixed reviews. It reruns structural and deployment checks, reopens edits from bytes, scores every primary reader result and supplementary intervention, computes paired intervals, and verifies the [numeric digests](checks/verified.json) before rendering the report. Execution speed and filesystem caches can vary. The rerun rewrites timing fields, so numeric comparison omits only the newly measured commit_us column from the affected CSVs. The original SHA256SUMS should be used on the intact archive. Use a fresh copy for each full replay. Detailed structural and retrieval screens have their own commands in [codecs](analysis/structural/README.md) and [voting](analysis/retrieval/README.md). The optional codec timing screens refresh the timing tables.

## Live inference and assembly

The exact service launchers are [launch.sh](launch.sh), [gpu.sh](gpu.sh) and [worker.py](worker.py). The [first reader worker](worker_primary.py) was the version in use during the initial large-model run. The later worker also performs two small-reader-only analyses. Inputs to online deployment are a memory packet and a user message. Gold keys and review judgments are local to evaluation. No network is provided to the inference container. Outside the container set SPARK to your authorized SSH target. Machine addresses and keys are omitted. Use a new working directory for another independent live run. The launcher refuses to create an existing run and each cached completion is checked against the exact prompt SHA before reuse. Resume an interrupted worker with `bash launch.sh resume large` or the appropriate task name, then retrieve the completed directory. GPU requirements, snapshot paths, Docker image ID and timings are in [protocol](EXPERIMENTS.md) and logs. The shared model weights and container are not distributed.

Set CE to an existing local cross-encoder/ms-marco-MiniLM-L6-v2 snapshot matching [checksums](logs/ce_local.sha256). The CPU reranker used torch 2.7.1+cpu and transformers 4.53.3. The recorded commands below are in dependency order. Some independent checks originally ran while the GPU was working. Reproduction of the fixed panels needs no data download. See the three panel notes and [key construction](data/KEYS.md) for sampling and independent annotations.

```bash
./run setup10.py
./run packets.py
./run gold.py
bash launch.sh write > logs/write.log 2>&1
bash launch.sh get write
./run build.py live > logs/build.txt
bash launch.sh large > logs/large.log 2>&1
bash launch.sh get large
./run masking.py
./run context_audit.py
./run checks/misses.py
./run analysis/acquisition.py > logs/acquisition.txt
./run analysis/retrieval/screen.py
./run analysis/retrieval/votes.py
./run analysis/retrieval/intervene.py
./run supplement.py
cp data/post.json post.json
./run checks/deploy.py > logs/deploy.txt
./run checks/structural.py
./run checks/preflight.py
bash launch.sh small > logs/small.log 2>&1
bash launch.sh get small
./run measure.py large > logs/score_large.txt
./run behavior.py large
./run checks/path_audit.py
./run measure.py small > logs/score_small.txt
./run behavior.py small
./run interventions.py > logs/score_extra.txt
./run readback.py | tee logs/readback.txt
./run tables.py
./run analysis/sensitivity.py large small audit
./run analysis/figures.py
python3 -B analysis/render.py
./run checks/report.py
```

A changed writer, presentation or sampled path requires a new independent evidence review of changed texts. Never transfer the archived blind grades on the basis of ID alone. In particular regenerate judgments after masking, retrieved reviews after context_audit, the targeted loss inspection after checks/misses and the supplemental path review after checks/path_audit. The first run used independent AI reviewers and three selected human spot checks. Blind reviews are scientific inputs with uncertainty. They are not model calls hidden in the deployment cost. No GPU-time claim is made for external authoring or review.

## Minimal packet example

[service.py](service.py) exposes a full-context local codec and correction journal. The command that renders the model messages can be connected to the reader. The final example supplies a test fixture as the model decision. It creates files in a new temporary folder. A committed patch describes a request and never executes an external booking.

```bash
work=$(mktemp -d)
printf '%s\n' '["User: Reserve Oak for Tuesday."]' > "$work/turns.json"
./run service.py create source "$work/turns.json" "$work/first.bin"
./run service.py request "$work/first.bin" 'User: Move it to Monday.'
./run service.py update "$work/first.bin" 'User: Move it to Monday.' 'EDIT|Tuesday|Monday|0' "$work/next.bin"
./run service.py active "$work/next.bin"
./run service.py view "$work/next.bin"
```

The optional command `node checks/display.js` runs a minimal DOM simulation on all 90 choices of model, endpoint and cost. It tests script output, not browser layout. To repeat structural screens, run the six commands in [the structural guide](analysis/structural/README.md) after replay or in a second copy. Logs retain startup warnings and generation counts. Whitespace at line ends was removed from worker status lines. The CSV completion fields and gzipped model outputs retain the model's actual spacing.
