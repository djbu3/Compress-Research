# Replay commands and run state

Use the lab directory as the starting point. Set RAW to the local source root matching [these hashes](../access-20261214/NEXT.md). Keep the private output directory on authorized machines. The scripts use Python 3.12, NumPy 2.5.5 and a local Docker image pinned by digest. Exact files and model revisions appear in [the experiment code](../../spark_e4b). All generation uses the native chat template without thinking, greedy decoding and seed 17 plus the repeat number. Inputs exceeding server limits and incomplete outputs fail. The judge always uses seed 17.

```bash
umask 077
source .venv/bin/activate
python -m unittest discover -s tests
python -m gemma_memory_lab prepare --format locomo --data "$RAW/locomo/locomo10.json" --out data/locomo
python -m gemma_memory_lab prepare --format longmemeval --data "$RAW/longmemeval-s/longmemeval_s_cleaned.json" --out data/lme-asof
python -m gemma_memory_lab build-bank --mode raw --link --config configs/local.json --sessions data/locomo/sessions.json --out banks/lo-linked
python -m gemma_memory_lab build-bank --mode raw --link --config configs/local.json --sessions data/lme-asof/sessions.json --out banks/lme-linked
export LAB=$PWD SRC=$PWD/spark_e4b PYTHONPATH=$PWD:$PWD/spark_e4b
mkdir -p runs/private-replay
cd runs/private-replay
cp "$SRC"/*.py "$SRC"/*.sh "$SRC"/receipt.json .
python "$SRC/panels.py" raw linked ranked order time wide prompt format focus witness
python "$SRC/panels.py" --repeat 1 raw linked
python arms.py g distill linked --panel dev
python arms.py r direct raw linked --panel dev
for m in plain card event; do python controlled.py "$m"; done
```

On the DGX, stage scripts and private job files under a mode-700 directory. The service container only mounts its role directory, the worker and read-only model storage. The evaluation host needs dev.json and dev_targets.json. Run the following in separate shells as applicable. Set READER_MODEL to the separate local Qwen reader directory. Set up the judge snapshot in the local Hugging Face cache as in start.sh. The public Gemma revision was already available locally and verified byte for byte. Never put credentials or traces in git.

```bash
python3 verify.py model google/gemma-4-E4B-it 4ecc2ba63bcac23ba4a767fc87025b1450f84c9c
python3 verify.py "$READER_MODEL" Qwen/Qwen3-4B-Instruct-2507-FP8 8591804019c8b22094c3b5b4454e0edc05dffc98
bash prepare_judge.sh
bash prepare_guard.sh
bash waitjudge.sh
# Original a_0 b_0 c_0 used bash start.sh g with only those jobs queued.
# Use a matching guarded repeat for subsequent comparisons.
bash guard_start.sh g
bash grade.sh a_0 b_0 c_0
bash grade.sh a_1 b_1 order_0 time_0 wide_0 focus_0 format_0 prompt_0 witness_0
bash next.sh
```

Return the role directories privately to the lab run directory. Check the independent judge prompt against every prediction, answer and input hash.

```bash
python "$SRC/board.py" g dev a_0 b_0 c_0 --raw "$RAW" --save dev_first.json
```

Outstanding at the first checkpoint: controls, brief, repeats, fixed reader, supervised intervention and frozen transfer.

## Supervised chooser

Only benchmark answers from the model and the question with its records enter the choice directory. Run on the private host after the repeat finishes. Training uses a separate process with the same local Gemma checkpoint. The judge was idled before training for hardware headroom.

```bash
python3 preference.py dev a_1 b_1 focus_0
bash run_training.sh
```

The actual adapter is in the private DGX study directory gemma4lab_1214_1411 under the path in [checkpoint.json](checkpoint.json). Its reference, training code and aggregate diagnostics are published here. It should only be used with this parent and the A/B protocol. Preserve the installed tokenizer and output softcap.

```bash
python "$SRC/audit_briefs.py" > brief_audit.json
python "$SRC/panels.py" calendar frame register
python "$SRC/controlled.py" calendar
python "$SRC/controlled.py" plain --transfer
python "$SRC/controlled.py" calendar --transfer
python "$SRC/challenge.py" 568832
# On the private host, with judge service active or queued
bash prepare_reader.sh
bash reader_start.sh r
bash reader_grade.sh
bash grade.sh calendar_0 frame_0 register_0
```

```bash
python "$SRC/choose_score.py" dev 1cc256003f9168a0b17af5ddb9782315507b0314eae214a33f614fd712a80735 > choice_natural.json
for m in actor atom ledger; do python "$SRC/controlled.py" "$m"; done
python "$SRC/panels.py" ledger
```

```bash
python "$SRC/challenge.py" 568832 --score > challenge.json
python "$SRC/probes.py" plain card event > probes_early.json
python -m unittest -q test_study
```

The first fixed reader startup requested more free device memory than was available during training. A smaller KV allocation then failed the server's required context test. The corrected reader uses the original context size and six GiB KV cache. No failed startup generated any answers.

```bash
python "$SRC/controlled.py" joined
python "$SRC/controlled.py" joined --transfer
python "$SRC/probes.py" plain card event calendar actor atom ledger joined > probes_full.json
python "$SRC/probes.py" --transfer plain calendar joined > transfer.json
python "$SRC/select_method.py"
python "$SRC/effect.py" > contrasts.json
python "$SRC/panels.py" --repeat 1 wide focus
# On the host, after staging these jobs
bash grade.sh focus_1 wide_1
```
