# Reproduce or resume the Spark study

The commit freezing the methods is `7af47e4`. [Selection](selection.json) pins the screening and replication aggregates. The private study directory on the authorized DGX is `~/gemma4lab_1214_1411`. Inputs and raw traces remain private. [Runtime](runtime.json) records the hardware family, image, software, architecture and template identities. [The adapter reference](checkpoint.json) locates the experimental choice update. It is excluded from the natural configurations.

## Source preparation on the lab host

Begin in `gemma_memory_lab` with a fresh local output tree. Set `RAW` to the authorized source root with [these file hashes](../access-20261214/NEXT.md). Existing trees with the same hashes can be reused. The raw bank builder only needs the configuration schema. It makes no calls to the historical models described by that file.

```bash
umask 077
uv venv --offline --python 3.12 .venv
uv pip install --offline numpy==2.5.5
source .venv/bin/activate
python -m unittest discover -s tests -q
export LAB="$PWD" SRC="$PWD/spark_e4b" PYTHONPATH="$PWD:$PWD/spark_e4b"
python -m unittest -q test_study
python -m gemma_memory_lab prepare --format locomo --data "$RAW/locomo/locomo10.json" --out data/locomo
python -m gemma_memory_lab prepare --format longmemeval --data "$RAW/longmemeval-s/longmemeval_s_cleaned.json" --out data/lme-asof
python -m gemma_memory_lab build-bank --mode raw --link --config configs/gemma4b.example.json --sessions data/locomo/sessions.json --out banks/lo-linked
python -m gemma_memory_lab build-bank --mode raw --link --config configs/gemma4b.example.json --sessions data/lme-asof/sessions.json --out banks/lme-linked
mkdir -p runs/private-replay
cd runs/private-replay
python "$SRC/panels.py" raw linked ranked order time wide prompt format focus witness calendar frame register ledger
python "$SRC/panels.py" --repeat 1 raw linked
python "$SRC/arms.py" g distill linked --panel dev
python "$SRC/arms.py" r direct raw linked --panel dev
for m in plain card event calendar actor atom ledger joined; do python "$SRC/controlled.py" "$m"; done
for m in plain calendar joined; do python "$SRC/controlled.py" "$m" --transfer; done
python "$SRC/challenge.py" 568832
```

Panels are pinned by hashes of ordered question IDs under [spark_e4b](../../spark_e4b). The private views and targets are separate. The LongMemEval adapter removed 1,475 future sessions across 76 of the 500 source histories before retrieval. No item was dropped from the study panel for missing marks or future evidence.

## Inference and judging on the DGX

Use a private directory with the study Python files and shell scripts, receipt.json, and the local model under `model/`. Set READER_MODEL to the pinned local Qwen reader directory. Stage the judge snapshot in its standard Hugging Face cache. The scripts assume the container image identified in runtime.json is available locally. Copy job files atomically into the matching role directory only. Keep dev.json, dev_targets.json and later reserved.json and reserved_targets.json at the study root. Only the role directory and read-only model and worker files are mounted for inference. No HTTP port is opened. Stage outputs privately back to the lab directory, including the corresponding immutable .job and .result files.

```bash
umask 077
python3 check_runtime.py model
python3 verify.py model google/gemma-4-E4B-it 4ecc2ba63bcac23ba4a767fc87025b1450f84c9c
python3 verify.py "$READER_MODEL" Qwen/Qwen3-4B-Instruct-2507-FP8 8591804019c8b22094c3b5b4454e0edc05dffc98
bash prepare_judge.sh
bash prepare_reader.sh
# Run workers in separate shells. Grade scripts wait for the named results.
bash waitjudge.sh
# Original first pass only, with just a_0, b_0 and c_0 staged
bash start.sh g
bash grade.sh a_0 b_0 c_0
# After that process exits, launch the guarded worker for the rest
bash guard_start.sh g
bash grade.sh a_1 b_1 order_0 time_0 wide_0 focus_0 format_0 prompt_0 witness_0
bash grade.sh calendar_0 frame_0 register_0 ledger_0
bash next.sh
```

Preflight requires a stopped READY response. Greedy decoding uses the native template, thinking disabled, seed 17 plus repeat index, judge seed 17. Guarded decoding rejects repetition. Neither incomplete responses nor excess-context inputs are truncated into accepted results. The initial order-only process was interrupted with no final artifact, then rerun in full under the guard. A worker watches once per second and exits on a STOP file between queue scans or on idle timeout. Archive its STOP file before restarting the same role. Run inference, training and judging sequentially if needed. The recorded DGX run released the judge during training and released Gemma before starting the fixed reader. Two fixed-reader startup attempts failed hardware allocation checks before any reader answers. The corrected configuration reserves six GiB of KV memory.

## Supervised choice experiment

Run these on the private host after the repeat and the perspective inputs are available. Only natural predictions and the unlabelled record context enter the choice job. The supervised updates are trained entirely on constructed scenes. The local training code was frozen at bbd028a.

```bash
python3 preference.py dev a_1 b_1 focus_0
bash run_training.sh
sha256sum tune/e4b-choice.safetensors
```

Bring back only the private dev.choices, dev.decision and diagnostic accuracy files under tune. For a fresh training run, supply its actual local adapter hash. The original hash is shown below. Never apply the delta to the tied input embeddings.

## Score, repeat and freeze on the lab host

```bash
python "$SRC/board.py" g dev a_0 b_0 c_0 --raw "$RAW" --save dev_first.json
python "$SRC/board.py" g dev a_1 b_1 --save repeated.json
python "$SRC/choose_score.py" dev 1cc256003f9168a0b17af5ddb9782315507b0314eae214a33f614fd712a80735 > choice_natural.json
python "$SRC/audit_briefs.py" > brief_audit.json
python "$SRC/challenge.py" 568832 --score > challenge.json
python "$SRC/probes.py" plain card event calendar actor atom ledger joined > probes_full.json
python "$SRC/probes.py" --transfer plain calendar joined > transfer.json
python "$SRC/select_method.py"
python "$SRC/effect.py" > contrasts.json
python "$SRC/panels.py" --repeat 1 wide focus
# Stage and run on DGX, then return results privately
bash grade.sh focus_1 wide_1
# Back on the lab host
python "$SRC/select_method.py" --freeze
python "$SRC/consistent.py" g dev screen repeat_panel --enqueue
python "$SRC/confirm.py"
```

The two replay nominations above are the actual winners of the first development pass. Runs can vary even with greedy decoding. To reproduce the exact locked transfer independently, copy selection.json, screen.json and repeat_panel.json from this report into a fresh replay directory before confirm.py. That script checks the digests and the declared selection rule. No transfer judgement influences the choice.

## Confirmation and fixed reader

Stage the frozen g/reserved and r/reserved jobs, the private reserved view and targets, and confirm_list.json. Run the following on the private host with the g and j services active, using separate shells. The switch script checks that every Gemma job has persisted before releasing the study's g worker. For a manual launch use `bash reader_start.sh r` instead of the switch.

```bash
python3 confirm_host.py g
python3 confirm_host.py r
bash reader_grade.sh
bash switch_reader.sh
```

Return all role directories privately and run the following on the lab host. For every --enqueue, stage the vote jobs on the DGX and bring the corresponding results back before running its scoring command. The audit preserves the original winners. It aggregates three blinded deterministic input orders, not three independent models.

```bash
python "$SRC/board.py" g reserved reserved_raw_0 reserved_linked_0 reserved_focus_0 reserved_wide_0 --save confirmation.json
python "$SRC/consistent.py" g reserved confirmation --enqueue
for panel in dev reserved; do
  python "$SRC/board.py" r "$panel" "${panel}_direct_raw_0" "${panel}_direct_linked_0" "${panel}_brief_linked_0" "${panel}_ground_linked_0" --save "fixed_$panel.json"
  python "$SRC/consistent.py" r "$panel" "fixed_$panel" --enqueue
done
python "$SRC/consistent.py" g dev screen repeat_panel > shared_dev.json
python "$SRC/consistent.py" g reserved confirmation > shared_reserved.json
for panel in dev reserved; do
  python "$SRC/consistent.py" r "$panel" "fixed_$panel" > "shared_fixed_$panel.json"
done
python "$SRC/describe.py" > LEADERBOARD.md
```

## Optional offline occurrence joins

These commands read annotation flags strictly in the evaluator. The joins are performed after answer generation. A missing citation can hide an uncited but faithful assertion, while a valid citation can accompany an unsupported assertion.

```bash
for panel in dev reserved; do
  python "$SRC/trace.py" "$panel" "$RAW" > "trace_$panel.json"
  python "$SRC/trace.py" "$panel" "$RAW" --reader > "trace_fixed_$panel.json"
done
```

After scoring both natural panels, run `python "$SRC/slices.py" > slices.json` for the post-evaluation breakdown by original question type.

## Speaker history, membership and counterfactual tests

Continue in the same private replay directory. Run source preparation and tests on the lab host. Keep scoring code and targets out of worker mounts. In this campaign g ran with guard_start.sh. For r the earlier natural development trials used reader_start.sh. For the remaining r jobs, prepare the normal reader then run the following on the private compute host. Start each worker with its role queue and stage the jobs in the same order listed below. Separate jobs use independent calls.

```bash
bash prepare_reader.sh
python3 prepare_protocol.py
sha256sum protocol_worker.py
bash protocol_start.sh r
```

Generate on the lab host. Probe tasks create identical role-specific inputs without expected answers. Use the original seeds, without regenerating sources from other campaigns.

```bash
python -m unittest -q test_study test_mechanism
python "$SRC/sets.py"
python "$SRC/sets.py" --repeat 1
python "$SRC/mechanism.py"
python "$SRC/scope_test.py"
python "$SRC/setscope.py"
python "$SRC/natural_counts.py"
```

Send only g/*.job and r/*.job to the corresponding answer workers. For the speaker history experiment, return the Gemma results and enqueue the following on the host with sets.json and sets_targets.json, then stage the j jobs privately.

```bash
for rep in 0 1; do
  for arm in raw wide diary; do
    python "$SRC/evaluate.py" g "sets_${arm}_${rep}" --panel sets --targets sets_targets --enqueue
  done
done
for role in g r; do python "$SRC/natural_counts.py" --score "$role" --enqueue; done
```

After the judge completes the natural jobs, return the private results and run these commands. The three artificial experiments use exact evaluation and have no judge dependency. Score Gemma's first experiment before the forecasts because its primary errors determine the fitted probabilities.

```bash
python "$SRC/board.py" g sets sets_raw_0 sets_wide_0 sets_diary_0 --save sets_first.json
python "$SRC/board.py" g sets sets_raw_1 sets_wide_1 sets_diary_1 --save sets_repeat.json
for role in g r; do
  python "$SRC/mechanism_score.py" "$role" > "mechanism_$role.json"
  python "$SRC/scope_score.py" "$role" > "scope_$role.json"
  python "$SRC/setscope_score.py" "$role" > "setscope_$role.json"
  python "$SRC/warning_rule.py" "$role" > "warning_$role.json"
  python "$SRC/natural_counts.py" --score "$role" > "counts_$role.json"
  python "$SRC/warning_rule.py" "$role" --natural > "counts_warning_$role.json"
done
python "$SRC/scope_score.py" r --first-test > forecast_r.json
```

The expected protocol_worker.py digest is `1cc3f25d603ceb9c606e394270b886d1f78da42c8d7b9c45fbe5875d00d9f993`. The worker records invalid-format failures for artificial tasks. Its early failure checks leave all strings accepted by the scoring grammar possible. It does not force a valid answer. A guard never changes a failure to a success.
