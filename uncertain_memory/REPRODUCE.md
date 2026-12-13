# Reproducing the private study

Use the directory uncertain_memory in the study branch, with its sibling studies present. The portable archive includes the needed sibling files. Tested on Linux x86-64 with the existing Python 3.12.14 environment, NumPy 2.2.6, CPU Torch 2.7.1, transformers 4.53.3, tokenizers 0.21.4, safetensors 0.8.0 and huggingface-hub 0.36.2. The launcher uses PYTHON_BIN if set and otherwise the original research environment, one compute thread, Python hash seed zero and local-only model loading. Run with assertions enabled. The report renderer used the system Python with markdown-it-py 3.0.0.

## Offline verification

No GPU or external corpus is needed for these checks. Preserve executable bits or restore them on extracted copies.

```bash
chmod u+x run
sha256sum --quiet -c FILES.sha256
python3 -B tests/audit_language.py
./run tests/audit_synth.py
./run tests/verify.py
```

The independent language audit uses the saved raw model outputs, hidden keys and manual-style AI reviews. The synthetic audit reconstructs all original chain runs and two shortcut controls. The third check verifies seed isolation, all Qwen prompt hashes, decoder ordering, the tree structure, exact stopping and the control using names. It writes a derived control table. Do not expect independent timing runs to have identical durations. Keep a pristine archive for hash checks.

## Replay from saved predictions

Use a separate working copy. The following commands are the original experiment entry points, ordered by dependencies. The training smoke phase fits the 381-byte policy table from simulation only. Each full simulation panel resumes from saved gzip files, and the reprice script independently reruns deterministic tree decisions. To recompute every simulation in a new location, use the staging helper below. The code does not contact any model API.

```bash
./run grade.py
./run simulate.py smoke
./run simulate.py run
./run forks.py
./run external.py
./run repeat8.py
./run stopping.py
./run coding.py
./run tests/verify.py
./run analysis/reconcile.py
./run analysis/reprice.py
./run analysis/tables.py
./run analysis/explorer.py
python3 analysis/render.py
node tests/explorer.cjs
```

For example, from the original complete directory one can create a disposable offline rerun without the earlier simulation caches.

```bash
scratch=$(bash stage.sh)
echo "$scratch"
cd "$scratch"
./run grade.py
./run simulate.py smoke
./run simulate.py run
./run forks.py
```

The reusable [timing logs](logs/) contain the original measurements. Most experiment jobs used the following GNU time format, with JOB replaced by the corresponding script and ARGS by any listed arguments.

```bash
/usr/bin/time -f 'wall_s=%e cpu_s=%U sys_s=%S rss_KiB=%M' ./run JOB ARGS
```

### Language sources and CPU commands

For fresh inference a full Git checkout is simplest. The original sampler used the existing FewRel cache. See [source integrity](natural/DATA.md), [controls](natural/CONTROLS.md) and the [old protocol](../learned_structures/transfer/PLAN.md). External public model files are not redistributed. The public release and DeBERTa can be cached through the following commands if absent. Confirm those hashes before fresh inference.

```bash
bash ../learned_structures/transfer/fetch.sh
bash get_nli.sh
(cd "$HOME/.cache/uncertain8/nli" && sha256sum -c "$OLDPWD/nli.sha256")
./run natural/sample.py
./run natural/confirm.py
./run natural/verify_data.py --confirm
./run natural/repeat.py
./run stimulus.py
./run second_inputs.py
./run controls.py
./run kin.py
./run repeat8.py
```

The original controls job had a slot conversion error. The [recorded repair](controls_repair.py) preserves the NLI results and verifies the corrected Study 7 adapters. The current controls.py is the corrected source. The repeated-sentence runner uses its frozen probability cache if present. Human-readable blind assessments are retained as scored inputs, with one original reader and a separate prose reader. Study 8 did not fit a neural model.

### Actual Spark commands

The shell variable SPARK_HOST below stands for the existing authorized private Spark destination. Paths, host address and authentication material are excluded. All calls used batch mode, pinned host keys and the personal research identity. Use an unused work directory for a fresh run. Model responses stored by prompt digest allow resumption. The first command in the original run created the directory. The second GPU invocation reuses the event prose. Avoid rerunning either for ordinary analysis.

```bash
SSH_SPARK=(ssh -o BatchMode=yes -o StrictHostKeyChecking=yes -o ConnectTimeout=8 -i "$HOME/.ssh/dgx_spark" "$SPARK_HOST")
tar cf - inference.py stimuli.json prompt.json gpu.sh | "${SSH_SPARK[@]}" 'umask 077; mkdir ~/uncertainty8_1213 && cd ~/uncertainty8_1213 && tar xf - && bash gpu.sh' > logs/gpu.txt 2>&1
"${SSH_SPARK[@]}" 'cd ~/uncertainty8_1213 && tar czf - qwen' | tar xzf -
tar cf - second.py second.json revised.txt second_gpu.sh | "${SSH_SPARK[@]}" 'umask 077; cd ~/uncertainty8_1213 && tar xf - && bash second_gpu.sh' > logs/second.txt 2>&1
"${SSH_SPARK[@]}" 'cd ~/uncertainty8_1213 && tar czf - qwen/slots qwen/prose_slots qwen/confirm_old' | tar xzf -
```

The isolated Docker jobs used the [existing model manifest](../locomo_discovery/frozen/assets/model_manifest.json). Qwen3-4B-Instruct-2507-FP8 revision 8591804019c8b22094c3b5b4454e0edc05dffc98, GB10, vLLM 0.1.dev19754+g3a0914114, GPU Torch 2.13.0+cu130, greedy seed 17, 640 output limit for original prose and 72 for structured responses, at most 48 per batch. Exact user and system prompts, output, per-token generated log probabilities, batch count and durations are saved. The host model directory was mounted read-only with networking disabled. No research was sent to a model service.

## Resource ledger

| Work | Wall seconds | Peak process RSS KiB if recorded |
|---|---:|---:|
| First Spark worker including 145.53 s initialization | 171.99 | 1,716,132 parent only |
| Second Spark worker including 148.69 s initialization | 158.83 | See second.txt, parent only |
| CPU controls including 2,904 NLI pairs | 125.27 | 707,512 |
| Correction and slot check | 2.78 | 340,616 |
| Known-kin control including gap and confirmation | 23.32 | 679,480 |
| Chain sweeps and original failed summary | 41.67 | 163,340 |
| Resumed summaries, no repeated trajectories | 19.63 | 65,540 |
| Three fork panels and paired scoring | 13.25 | 72,760 |
| Controlled natural transport | 10.62 | 190,484 |
| 12 naturally repeated pairs | 7.81 | 640,700 |
| New stopping comparison | 1.67 | 59,252 |
| Exact coding sweep | 1.38 | 50,680 |
| Token reprice and deterministic checks | 48.54 | 168,064 |

Both Spark jobs used the same model and each reserved a six-GiB KV cache. Peak whole-device memory was not measured. Worker clocks exclude remote transfer, Docker setup and teardown. CPU times are individual jobs and may overlap. Prediction caching avoided any new generation for policy experiments. The independent chain audit took about 48 seconds separately. Failed checks, setup and packaging are outside these individual rows. No extrapolation to production latency. The original study used several long batch jobs. Only the individual small policy screens qualify as inexpensive.

The staging procedure was tested through grade, simulate smoke, simulate run and forks. All 180 aggregate rows agreed exactly after excluding elapsed-time fields. The original lab used 86171 as the paired resampling seed. The model scoring and simulated policy cache are sufficient for the offline reproducibility checks. Full training of the underlying language models was outside this study.
