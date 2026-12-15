# Gemma hidden states over a sequence of retrieved memories

**Question** — When one more memory arrives, can a learned model tell whether Gemma should keep its previous answer or use the new one?

A GRU reads the frozen Gemma 4 E4B representation after each evidence addition. Layer 30 is the primary experiment. Blocks 24 and 36 are collected in the same forward passes for comparisons. The unmodified Gemma reader and Mnemo v0.3.0 remain available. [What was actually tested](../runs/belief-20261215/RESULTS.md) · [Spark handoff](../runs/belief-20261215/NEXT.md)

## First run on the original DGX Spark

From the repository root on the DGX, with the previous campaign's local Docker image, NVIDIA runtime and pinned checkpoint available, run

```bash
bash gemma_memory_lab/belief/spark.sh
```

The launcher defaults to `$HOME/gemma4lab_1214_1411/model` and `$HOME/mnemo-private/belief-20261215`. Supply both paths as positional arguments to override them. It mounts the code and weights read-only, disables networking and uses the image ID from [the original study](../spark_e4b/launch_latent.sh). It requires no API keys. The controlled run produces 480 case histories with five observations each. Results appear on the host at `$HOME/mnemo-private/belief-20261215/layer30/results.json` by default.

If the old image is unavailable, the native command below runs the same experiment with a compatible CUDA PyTorch environment. All remaining commands start inside `gemma_memory_lab`. Outputs belong in a separate private directory outside Git.

```bash
cd gemma_memory_lab
umask 077
export PYTHONPATH="$PWD/../mnemo_luna${PYTHONPATH:+:$PYTHONPATH}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export MODEL="$HOME/gemma4lab_1214_1411/model"
export RUN="$HOME/mnemo-private/belief-20261215"
python3 -m pip install -r belief/requirements.txt
bash belief/run.sh spark "$MODEL" "$RUN"
```

Use Python 3.12 with the correct PyTorch build for the platform. The loader checks all seven files in [the Spark receipt](../spark_e4b/receipt.json) for `google/gemma-4-E4B-it` at `4ecc2ba63bcac23ba4a767fc87025b1450f84c9c`. Supply a clean checkpoint directory. Extra configuration files, alternate weights and mismatched tokenizer rows fail closed. No model downloads occur in the experiment.

## CPU verification

In a clean Python environment with the dependencies above, run

```bash
python3 -m unittest discover -s belief -t . -q
bash belief/run.sh smoke
```

The smoke run uses a seeded random 42-block Gemma 4 with width 32. It exercises the real Transformers implementation, reads 240 prefixes, trains 14 methods with three seeds and reloads a GRU in a fresh process. Its scores only test the software. An optional second argument gives a private output path. Repeating the exact command there reuses verified captures, refits the probes and checks inference again. Use a new path for a changed protocol.

## What the tracker observes

Suppose a question asks for the current expiry time of cache A.

| Step | Additional record | Correct current answer |
|---|---|---|
| 0 | No evidence | Unknown |
| 1 | Cache A uses 15 minutes | 15 minutes |
| 2 | Cache B uses 10 minutes | 15 minutes |
| 3 | Let's discuss cache A | 15 minutes |
| 4 | I changed it to 20 minutes | 20 minutes |

With the same last sentence, changing step 3 to cache B keeps A at 15. A future plan to set it to 20 also keeps it at 15. Each controlled group crosses the two referents with two meanings of the last statement. Only one of four final values changes. Choice order is randomized per group. The synthetic domains differ across train, validation and test. Sentence forms recur, so this is a limited check of composition.

For every step `t`, [collect.py](collect.py) runs the question after the evidence and reads the final prompt token before any answer is emitted. The hidden state comes from the output of `model.model.language_model.layers[29]` for block 30. No layer weight is changed.

- `global_h[t]` comes from the question, optional fixed brief and all evidence through step `t`.
- `local_h[t]` comes from the question and only the newest evidence block. Step zero here always contains the question alone.
- `hybrid_gru` consumes the normalized cumulative state, normalized local state and difference between successive normalized cumulative states. The first difference is zero. The GRU state starts over for each question.
- Three heads predict current answer correctness, a distribution over four adjacent-answer outcomes, and whether the reference should change. The third head is supervised only when genuine prefix references exist.

The four outcomes are both wrong, previous wrong and current right (repair), previous right and current wrong (damage), and both right. Both answers are compared with the **same reference at the newer step**. A legitimate correction can therefore count as a repair even if the old answer was correct when first given. At the final step, choose the previous answer if `P(damage) > P(repair)`. On a tie use the full-evidence answer. This choice is made after reading the new evidence. It cannot invent a missing third answer.

The probabilities are learned estimates of answer outcomes. They have no guaranteed calibration. The optional change label describes a change to the target value, which can occur even when both Gemma answers are wrong. This experiment reads activations without intervening on them. During research, free-response capture generates an answer for each prefix. This work adds no calls to the deployed Mnemo pipeline.

## Check whether the GRU earns its place

The preselected main comparison is `hybrid_gru` against the full-evidence Gemma answer. The main control for recurrence is `hybrid_mlp` with identical per-step features. Also compare `hybrid_lstm`, `shuffled_gru`, `question`, `confidence`, `confidence_gru`, `embeds_gru`, `static`, `two`, `mean`, `local_gru`, `global_gru` and `delta_gru`. The shuffled control permutes earlier intermediate feature vectors within each prefix. The original order is still encoded in cumulative states and differences. It tests the tracker’s dependence on presentation order only.

Use `partitions.test` for native correctness, previous-answer correctness and the attainable best of the two answers. Under `arms.hybrid_gru.runs` check all three seeds, paired fixes, regressions, the source-group bootstrap interval for accuracy change, and `better_answer_chosen` out of `different_grade_pairs`. With few source groups, uncertainty is substantial. In the controlled study, inspect the number of whole quartets correct as well as missed changes and false updates. A constant preserve decision is correct on three of four change labels.

Brier loss is separated into squared mean bias and centered error. A better average forecast can coexist with worse decisions. Centering uses labels only during scoring. The final accuracy comparison is the primary outcome. Seeds vary probe training, with the same frozen Gemma outputs. Do not pool them as independent questions or pick a winner using the test set.

To evaluate the prespecified depth comparisons on the existing captures, run

```bash
for layer in 24 36; do
  python3 -m belief.train --data "$RUN/data" --traces "$RUN/traces" \
    --out "$RUN/layer$layer" --layer "$layer" \
    --arms static hybrid_mlp hybrid_gru hybrid_lstm
done
```

To use a fitted head on the test portion without loading a target or grade file, run

```bash
python3 -m belief.apply --inputs "$RUN/data/inputs.jsonl" \
  --traces "$RUN/traces" --trained "$RUN/layer30" --test-only \
  --arm hybrid_gru --seed 17 --out "$RUN/decisions.jsonl"
```

Each private row includes `p_correct` for every prefix, `transitions` and optionally `p_update` for each addition, the selected zero-based prefix and `selected_text`. Apply requires the same model, collector, decoding task and probe code. It rejects groups seen during fitting or validation. Leave off `--test-only` for a new set of disjoint groups. Use [the natural evaluation guide](NATURAL.md) for the actual Mnemo journals, an offline LoCoMo control and a separate speaker-attribution diagnostic.
