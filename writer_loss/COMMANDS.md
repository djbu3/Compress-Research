# Reproduce the experiment

## CPU replay

The release includes the exact writer outputs, check prompts and judgments, model parameters, query-pair logits, old witness groups and independent readings. Use Linux or WSL, Bash, GNU time and Python 3.12. The experiment used NumPy 2.2.6 and tokenizers 0.21.4. If the original research virtual environment is present, use the first block from the extracted study root.

```bash
sha256sum --quiet -c MANIFEST.sha256
chmod u+x run measure
bash replay.sh
```

For a new machine install the pinned dependencies first. Extract into a private directory on the Linux filesystem and keep executable bits.

```bash
python3 -m venv ../writer-env
export PYTHON_BIN="$(realpath ../writer-env/bin/python)"
"$PYTHON_BIN" -m pip install -r requirements.txt
chmod u+x run measure
bash replay.sh
```

The script creates a new empty work area and leaves the released outputs intact. It fits the loss models from cached labels, rechecks adaptive sampling, rebuilds every chronological state and rank, verifies score inputs against the cache, computes history-level and lifetime statistics, and tests per-question reproducibility. Local timing columns can vary. If interrupted, rerun the commands from the interrupted step inside the new work area with ORIGIN set to the absolute prior/inputs directory and LIFELONG_MATH set to its parent. Traces and evaluation files skip completed history-policy pairs. Use a new work area after any policy change. The sealed GPU cache is for the exact shipped queries and records only.

## Executed commands and provenance

* [Executed shell transcript](research/invocations.json) includes the build and experimental shell commands, including failed attempts. SSH_SPARK replaces the private connection string. This is a historical transcript, not a script to replay.
* [Measured CPU invocations](logs/commands.tsv) include escaped Bash argument lists and UTC timestamps. Corresponding .time files record process wall seconds, user and system CPU seconds and KiB peak RSS. Review [the runner](replay.sh), [combined real runs](research/ready.sh) and [pair evaluation](research/finish.sh). The diagnostic supplement includes its separate exact commands. [Replay status](LOG.md) documents resumption.
* [Current writer](gpu/src/writer.py), [current loss instructions](gpu/src/rubric.py), [8B checks](gpu/src/label.py), [GB10 container invocation](gpu/launch.sh), [reranker](gpu/src/matched.py), [writer pins](research/model_manifest.json), [CE and dense pins](research/retrievers.json), [judge revision](research/download_judge.sh), [judge checksums](research/judge.sha256).
* [Wave one](logs/wave1.log), [wave two](logs/wave2.log), [reranking log](logs/rerank.log), [failed first run](logs/realverify.log). The container reported Torch 2.13.0+cu130, vLLM 0.1.dev19754+g3a0914114 and Transformers 5.15.0. The 4B and 8B models ran greedily, seed 17, maximum context 4,096, maximum outputs 640 and one respectively. Network access within the container was disabled.
* The versioned scope hashes refer to the initial label implementation archived as failed/label_v1.py. The revised prompt differs as documented in the log. Turn feature code and adaptive sampler settings have their own frozen checksums. The study used the same generator prompt and model weights as the earlier archive.

## GPU stages

These are the effective commands on the personal Spark in the existing study directory after projecting inputs. The current files already contain the outputs. A new inference run requires isolating the desired input directories in a fresh work tree and provisioning the same local model mounts. Reusing prior results avoids those costs. The raw/atom ordering in wave one was arranged with the queue_real marker. Its rejected atomic check predates the updated rubric. The commands below spell out the successful parts without repeating failed calibration calls.

```bash
cd "$HOME/writer_loss_1213"
bash gpu/launch.sh writer event:seed,control,transfer
bash gpu/launch.sh present seed control transfer
bash gpu/launch.sh label raw seed control transfer
# Adaptive input is created locally with src/learn.py adaptive, graph/seed.py and src/project.py.
bash gpu/launch.sh writer event:adaptive
bash gpu/launch.sh present adaptive
bash gpu/launch.sh label adaptive atom
# Project the distinct missing query and visible passage combinations locally first.
bash gpu/launch.sh matched all
```

The graph step uses python3 -B graph/seed.py --adaptive design/error.json after ./run src/learn.py adaptive. The prior real drafts came from prior/inputs/writers2. The generated conversation projection for each graph cohort excludes graph propositions, and the checker receives its separate post-generation task. Different software or accelerator batch shapes may change floating-point decisions. The cached replay verifies this exact realization. It is not a fresh sample of generator randomness.

## Offline report

```bash
python3 research/results.py
python3 research/explorer.py
node research/test.cjs
python3 research/render.py
```

The chart test exercises all 60 combinations of two retrievers, three cost axes and ten quality measures using a simulated DOM. It checks control flow and numeric outputs. It does not perform browser layout testing.
