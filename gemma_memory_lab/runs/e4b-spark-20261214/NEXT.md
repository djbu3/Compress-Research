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

## Parallel OpenRouter screens

The user-authorized wrapper saves the credential in the local private configuration directory. The Python client reads it directly, checks file permissions and sends only generated questions to OpenRouter. No shell argument, environment dump, conversation, target, credential or raw response is in this report. Use a fresh private replay directory. The first command is an exact readiness check. Subsequent invocations resume from local receipt files, including errors. Repeating a completed invocation reuses the requests. The provider alias is not a frozen weight snapshot.

```bash
python "$SRC/luna.py"
for study in twin revisions partition_screen states parcel; do
  python "$SRC/luna.py" "$study" --parallel 8
done
python "$SRC/luna_score.py" > luna_twin.json
python "$SRC/revision_score.py" luna > revisions_luna.json
python "$SRC/equal_score.py" luna > partition_luna.json
python "$SRC/state_test.py" --score luna > states_luna.json
python "$SRC/parcel.py" --score luna > parcel_luna.json
```

## New Gemma and fixed-reader experiments

Generate each stage, return its .result file before a dependent stage and use the workers above. The swap is also run on r. Other new stages use g. The parcel transfer uses the original g worker with the repetition guard, independent of any trained output rows.

```bash
python -m unittest -q test_study test_mechanism test_interventions
python "$SRC/report_swap.py"
python "$SRC/revisions.py"
python "$SRC/equal_total.py"
python "$SRC/state_test.py"
python "$SRC/fold_test.py"
python "$SRC/fold_factor.py"
python "$SRC/parcel.py"
# Stage the generated .job files and return .result files before scoring.
for role in g r; do python "$SRC/swap_score.py" "$role" > "swap_$role.json"; done
python "$SRC/attribution.py" > attribution.json
python "$SRC/revision_score.py" g > revisions_g.json
python "$SRC/equal_score.py" g > partition_g.json
python "$SRC/state_test.py" --score g > states_g.json
python "$SRC/fold_test.py" --score > fold_g.json
python "$SRC/fold_factor.py" --score > fold_factor.json
python "$SRC/parcel.py" --score g > parcel_g.json
# The original counting jobs must have finished. Stage and return each job in turn.
python "$SRC/review.py" inventory
# g/inventory
python "$SRC/review.py" review
# g/review
python "$SRC/review_score.py" --enqueue
# j/review, retaining the original j/counts_g and j/counts_r decisions
python "$SRC/review_score.py" > review.json
```

## Complementary binary supervision

Use the same private replay directory on the lab host. The base reader uses the weights and template above. The binary test uses Transformers and two logits. It is a separate comparison from free generation in vLLM.

```bash
python "$SRC/pair_sources.py"
cp "$SRC"/{train.py,pair_train.py,prepare_pair.sh,jobs.py,launch_pair.sh} .
bash prepare_pair.sh
```

Stage only pair/{train.inputs,train.labels,fresh.inputs,transfer.inputs,pair_base.py,pair_train.py,jobs.py} and launch_pair.sh. Never stage fresh.labels or transfer.labels. Run the following inside the private study directory on the DGX, with a new pair subdirectory for independent retraining.

```bash
bash launch_pair.sh
sha256sum pair/event-{ce,paired}.safetensors
```

Return only pair/{pair_receipt.json,fresh.decision,transfer.decision} to the private replay directory. Run `python "$SRC/pair_score.py" > pair_training.json` on the lab host. The receipt records the checkpoint hashes and the roles. The sign of each two-logit difference is sufficient to reconstruct the paired correctness scores. The binary adapters do not enter any generative benchmark arm.

## Binary operations and follow-up transfers

Reuse the Python environment and private staging rules. The three readers see identical generated prompts. Worker j acts only as a reader in these two completely synthetic jobs. Scoring is exact. Natural judge jobs use the same pinned protocol and never use an answer generated by j. Enqueue operation before polarity. Both operate on generated questions.

```bash
python "$SRC/operation.py"
python "$SRC/luna.py" operation --parallel 8
python "$SRC/polarity.py"
# After returning all operations from the private compute host
for role in g j luna; do python "$SRC/operation_score.py" "$role" > "operation_$role.json"; done
for role in g j; do python "$SRC/polarity_score.py" "$role" > "polarity_$role.json"; done
```

The following commands assume the original counts and review results have been returned. Send only inference jobs to g. Return every .result before continuing with a dependent step. Run the upper-bound calculation offline after grading.

```bash
python "$SRC/count_bounds.py" "$RAW" > count_bounds.json
python "$SRC/natural_ops.py"
# Return all g/ops_ results including ops_events before the next command.
python "$SRC/natural_ops.py" --state
python "$SRC/quantities.py" counts
python "$SRC/quantities.py" prepare
# Return g/extra_base and g/extra_propose before creating units_extra.
python "$SRC/quantities.py" extra
```

To evaluate the three Gemma heads on the original candidate questions, create a private input-only file on the lab host. Use the same pair directory and trained files on the DGX.

```bash
python - <<'PY'
from review import generate, get, json
_,inputs=generate()
assert inputs==get("g/review.job")["inputs"]
with open("pair/natural.inputs","w") as f:
    f.write(json.dumps(inputs,ensure_ascii=False))
PY
cp "$SRC/transfer_head.py" pair/
cp "$SRC/launch_transfer.sh" .
# Stage these three files, then on the DGX
bash launch_transfer.sh
```

Bring pair/natural.decision back to the lab host along with the g results for all stages above. For each job that needs new judgements, stage its j/natural_*.job and return its j/natural_*.result. No job is emitted if every judge input already has a verdict. Then run the last two steps.

```bash
for name in ops heads units extra; do python "$SRC/followup_score.py" "$name" --enqueue; done
# Return new judge results before scoring
for name in ops heads units extra; do python "$SRC/followup_score.py" "$name" > "natural_$name.json"; done
python "$SRC/describe.py" > LEADERBOARD.md
```

## Candidate identity and decision scope

Keep the generated screens separate from the private natural data. All commands below run on the lab host inside the private replay directory. Stage only new .job files to the corresponding queue and retrieve .result files. The Luna client uses the local credential and only accepts named synthetic suites. Its calls are external and restricted to the OpenAI provider. Use one job per fresh name to avoid mixing previous receipts with replications.

```bash
python -m unittest -q test_study test_mechanism test_interventions test_transfer test_reliability
python "$SRC/discovery.py"
python "$SRC/luna.py" discovery --parallel 8
python "$SRC/resolve_events.py"
python "$SRC/luna.py" factors --parallel 8
python "$SRC/witnesses_count.py"
python "$SRC/localize.py"
python "$SRC/context_scope.py"
# Retrieve g/{discovery,factors,witness_direct,witness_units,witness_pick,localize,local_turn,session_scope}.result
for who in g luna; do
  python "$SRC/discovery_score.py" "$who" > "discovery_$who.json"
  python "$SRC/resolve_events.py" --score "$who" > "factors_$who.json"
done
python "$SRC/localize.py" --score > localize_g.json
python "$SRC/residuals.py" > residuals.json
```

On the natural panels run the following steps **in order** for witness, spelled, local, session. The latter steps reuse earlier grades, including those for repeated answers. The first parser is strict, the next accepts zero in words. The offline audit uses occurrence labels only after generation.

```bash
name=witness
python "$SRC/followup_score.py" "$name" --enqueue
# Return j/natural_<name>.result before the next line. Repeat for the other three names.
python "$SRC/followup_score.py" "$name" > "natural_$name.json"
python "$SRC/witness_audit.py" "$RAW" > witness_audit.json
```

## Beyond quantity questions

The forecast was committed at 95a395f. For the main order study, archive transport.json, transport_targets.json, transport_indices.json and the per-role jobs and results privately. The only published item identities are hashes of question IDs. Rebuild the reports on the lab host. Do not stage transport_targets.json. Only j receives binary grading prompts including reference answers.

```bash
python "$SRC/transport.py"
python "$SRC/exchange.py"
python "$SRC/luna.py" exchange --parallel 8
python "$SRC/pivotal.py"
python "$SRC/luna.py" pivotal --parallel 8
# After return of all three g results
for who in g luna; do
  python "$SRC/exchange_score.py" "$who" > "exchange_$who.json"
  python "$SRC/pivotal_score.py" "$who" > "pivotal_$who.json"
done
python "$SRC/transport_score.py" --enqueue
# After return of j/transport.result
python "$SRC/transport_score.py" --raw "$RAW" > transport_scores.json
```

## Selecting among responses from the same model

The intervention was fixed at 206562d. Work from a fresh readout directory. Use the pinned pair_base.py produced by prepare_pair.sh. The supervised role sees only training correctness for the four outputs per calibration question. The fitting program has no test labels and sees no gold answers. For transfer it receives only questions and proposed answers, with a separate question-only control. Never upload features, labels or traces to GitHub.

```bash
python "$SRC/readout.py" --training
cp "$SRC"/{readout_train.py,jobs.py} pair/pair_base.py readout/
cp "$SRC"/launch_readout.sh .
# Stage launch_readout.sh and readout/{readout_train.py,jobs.py,pair_base.py,fit.inputs,fit.labels,test.inputs}.
# On the Spark from the private study directory
bash launch_readout.sh
sha256sum readout/readout-*.safetensors
# Return readout/{readout_receipt.json,test.decision} to the lab host
python "$SRC/readout_score.py" > readout_scores.json
python "$SRC/describe.py" > LEADERBOARD.md
```

## Inference guard, source checks and repeated judgements

Two attempts at the original synthetic pivotal queue failed to reach a first batch checkpoint. Neither produced a result. The final attempt uses an early failure check only for that one synthetic name language. Build from the pinned guard_worker.py and guard_start.sh, then stage pivotal_worker.py and pivotal_start.sh in the private study directory. The guard registers an invalid reply as soon as the generated text contains a character outside the union of all allowed names and UNKNOWN, preserving letters, whitespace and permitted formatting. It never restricts next-token choices or converts a stopped invalid prefix to an accepted answer. The judge is unchanged. Use the original worker for every other g job.

```bash
python "$SRC/prepare_pivotal.py"
sha256sum pivotal_worker.py
# On Spark, with only the pivotal job pending under g
bash pivotal_start.sh g
```

The expected worker digest is `49c7de804652a14ac24ef3467f8c936161ebf2d567c55d235f4fda832b42f2c8`. Independent primary verdicts remain on file. To check presentation and scoring, run on the lab host in the private replay directory.

```bash
python "$SRC/transport_audit.py" > transport_overlap.json
python "$SRC/source_position.py" > source_position.json
python "$SRC/transport_score.py" --repeat --enqueue
# Return j/transport_check.result after the same pinned judge completes it.
python "$SRC/transport_score.py" --raw "$RAW" --repeat > transport_repeat.json
python "$SRC/readout_score.py" --repeat > readout_repeat.json
python "$SRC/describe.py" > LEADERBOARD.md
```

The last two score files reuse every trained head and every answer. Only the test verdicts are replaced by the majority of three shuffled or original judgements of the same text. A majority requires at least two identical, valid votes. The training labels are unchanged.

## Restricted response control and offline calendar evaluation

Use a clean names directory and the same pair/pair_base.py as above. All prompts for the first control are synthetic. For the calendar audit only the evaluator receives the constructed grade requests. Do not send these constructed strings to any reader.

```bash
python "$SRC/prepare_names.py"
cp "$SRC"/{fixed_names.py,jobs.py} names/
cp "$SRC"/launch_names.sh .
# Stage launch_names.sh and names/{vocab.json,names.inputs,name_base.py,jobs.py,fixed_names.py}
# Run on the DGX
bash launch_names.sh
# Return names/names.decision to the lab host
python "$SRC/pivotal_score.py" finite > pivotal_finite.json
python "$SRC/date_validity.py" --enqueue
# Return j/date_validity.result
python "$SRC/date_validity.py" > date_validity.json
```

## New natural questions and transfer of the selectors

Use the same original role queues. The 160 question hashes in intent_ids.json record the selection. The choice of cue and comparison was committed at b90f7d2. Keep all experiment inputs, proposed answers, raw data and grading requests private. Run the following in the replay directory.

```bash
python "$SRC/intent.py"
# Stage g/intent.job and return g/intent.result before continuing
python "$SRC/intent_score.py" --enqueue
python "$SRC/intent_score.py" --repeat --enqueue
python "$SRC/intent_score.py" --inputs
cp "$SRC/intent_transfer.py" readout/
cp "$SRC/launch_intent_heads.sh" .
# Stage j/{intent,intent_vote}.job and separately readout/{intent.inputs,intent_transfer.py} plus launch_intent_heads.sh
# Use the same frozen readout directory on Spark
bash launch_intent_heads.sh
# Return j/{intent,intent_vote}.result and readout/intent.decision to the lab host
python "$SRC/intent_score.py" --heads > intent_scores.json
python "$SRC/intent_score.py" --heads --repeat > intent_repeat.json
python "$SRC/describe.py" > LEADERBOARD.md
```

The following evaluations are separate diagnostics. Do not use the question types, source annotations or assessment criteria as reader inputs. Only the independent evaluator receives the criterion questions. Each frozen grader condition applies to every arm of its own panel. Keep original grades and the two repeat votes.

```bash
for panel in transport intent; do
  python "$SRC/opportunities.py" "$panel" "$RAW" > "${panel}_opportunities.json"
  python "$SRC/preference_audit.py" "$panel" --enqueue
done
# Return j/{preference_transport,preference_intent}.result before scoring
for panel in transport intent; do
  python "$SRC/preference_audit.py" "$panel" > "preference_${panel}.json"
done
```

## Semantic probes and activation interventions

Use the original private replay directory with all the worker receipts and the pair/ training loader. The original and derived loader are immutable. The [interventions](MECHANISM.md) were frozen before extraction. Stage only the files named below. The Spark mount is isolated and the model directory is read-only. The returned state arrays, outputs, model text and manifests containing input hashes stay private. Each worker reuses the image in runtime.json. Verify any existing output directory first, or use an empty one.

```bash
export OPENBLAS_NUM_THREADS=1
python "$SRC/latent_inputs.py"
cp "$SRC"/{latent_forward.py,jobs.py} latent/
cp "$SRC/launch_latent.sh" .
# Stage launch_latent.sh plus latent/{jobs.py,latent_base.py,latent_forward.py,operation.inputs,polarity.inputs,chrono.inputs,recall.inputs,apply.inputs}
# On Spark
bash launch_latent.sh
# Return latent/{manifest.json,artifacts.json,operation.npz,polarity.npz,patch.npz,chrono.npz,recall.npz,apply.npz}
# On lab host
python "$SRC/latent_score.py" > latent_semantic.json
python "$SRC/plot_layers.py" > layers.svg
python "$SRC/latent_natural.py" > latent_natural.json
python "$SRC/latent_natural.py" --repeat > latent_repeat.json
python "$SRC/context_inputs.py"
cp "$SRC"/{latent_forward.py,context_forward.py,jobs.py} context/
cp latent/latent_base.py context/
cp "$SRC/launch_context.sh" .
# Stage launch_context.sh plus context/{jobs.py,latent_base.py,latent_forward.py,context_forward.py,absent.inputs,only.inputs,empty_recall.inputs,empty_apply.inputs}
# On Spark
bash launch_context.sh
# Return context/{context.json,absent.npz,only.npz,empty_recall.npz,empty_apply.npz}
# On lab host
python "$SRC/context_score.py" > context_scores.json
python "$SRC/describe.py" > LEADERBOARD.md
python "$SRC/divergence_inputs.py"
cp "$SRC"/{latent_forward.py,divergence_forward.py,fork_tokens.py,jobs.py} divergence/
cp latent/latent_base.py divergence/
cp "$SRC/launch_divergence.sh" .
# Stage launch_divergence.sh plus divergence/{jobs.py,latent_base.py,latent_forward.py,divergence_forward.py,fork_tokens.py,natural.inputs}
# On Spark
bash launch_divergence.sh
# Return divergence/divergence.result after exit
# On lab host
python "$SRC/divergence_score.py" > divergence_scores.json
```

## Prospective transfer to new BEAM conversations

[BEAM](https://huggingface.co/datasets/Mohammadta/BEAM) by Mohammad Tavakoli and collaborators is distributed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). This study selects a subset, separates original exchanges, derives private prompt timelines and uses the pinned independent criterion grader. Do not commit any source conversations. Use a private lab host with the same prepared prior data for overlap checks. Keep the full directory blind/ on that host.

```bash
export OPENBLAS_NUM_THREADS=1
uv pip install --python "$LAB/.venv/bin/python" --only-binary :all: duckdb==1.4.4
mkdir -p blind
curl -fLsS https://huggingface.co/datasets/Mohammadta/BEAM/resolve/3205395e897e7318c7b094ef4e6047b9b82dbb03/data/100K-00000-of-00001.parquet -o blind/100k.parquet
python "$SRC/independent.py"
# Use only g/external.job with the original guard_start.sh g worker. Return g/external.result
python "$SRC/external_score.py" --enqueue
# Stage j/{external,external_vote}.job with the original judge_start.sh j. Return both .result files
python "$SRC/external_inputs.py"
cp "$SRC"/{latent_forward.py,external_forward.py,jobs.py} external/
cp latent/latent_base.py external/
cp "$SRC/launch_external.sh" .
# Stage launch_external.sh plus external/{jobs.py,latent_base.py,latent_forward.py,external_forward.py,recall.inputs,apply.inputs,empty_recall.inputs,empty_apply.inputs}
# On Spark
bash launch_external.sh
# Return external/{external.json,recall.npz,apply.npz,empty_recall.npz,empty_apply.npz}
# On lab host
python "$SRC/external_score.py" > external_scores.json
python "$SRC/describe.py" > LEADERBOARD.md
(cd "$LAB" && python -m unittest -q test_study test_mechanism test_interventions test_transfer test_reliability test_natural test_latent test_response test_external)
```

## Post-test training and calibration checks

These analyses were designed after the external assessment. Run them in the same private replay directory with the feature and result files from the preceding commands. The training script uses only Gemma layer-30 states and the original primary intent labels for fitting. It never fits on external labels. Model revision and implementation hashes are in [runtime.json](runtime.json). The local private checkpoint directory is contrast/ under the replay directory. The [receipts](contrast_heads.json) identify each file by training source and head, including the constant effect. These are auxiliary readouts for selection only. The array for each nonconstant head contains one intercept, the 2,560 training feature means and the 2,560 fitted coefficients. Apply using the exact centering and normalization in contrast_head.py. The application policy uses the sign of the fitted difference with recall for ties.

```bash
export OPENBLAS_NUM_THREADS=1
python "$SRC/contrast_head.py" > contrast_heads.json
python "$SRC/calibration_audit.py" > calibration_audit.json
python "$SRC/describe.py" > LEADERBOARD.md
```

All study workers have finished. The judgments, prompts, temporary bundles, tensors, generated text, cached credentials and fitted parameters are excluded from Git. Preserve the existing experimental receipts and the failure counts. A new natural test must have a separate exposure audit. The eight BEAM histories in this report have now been evaluated.
