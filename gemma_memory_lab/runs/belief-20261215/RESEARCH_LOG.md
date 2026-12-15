# 2026-12-15 · Hidden-state trajectories

## Hypothesis and frozen comparison

Prior static readouts could estimate average success yet struggled to decide between answers to the same question. Test whether successive changes in the representation of a question and its evidence help select the more accurate of two adjacent answers. The primary model is a one-layer 128-unit GRU using local evidence, cumulative evidence and the change in cumulative evidence at block 30. No update is applied to Gemma. Readouts at 24 and 36 are secondary.

The primary comparison uses the full-evidence answer as control, with paired final accuracy, repairs and regressions. The recurrence comparison uses the same features with a pointwise MLP. The question, confidence, input embedding, static, mean, two-state, recurrent, shuffled and LSTM controls are defined in [tracker.py](../../belief/tracker.py). A difficulty forecast alone cannot establish an improvement. Review the decision on grade-changing pairs and the average-bias component of Brier loss.

The controlled generator produces 120 groups at seed 17 with 72 training, 24 development and 24 test groups. Each contains four matched histories. The controlled reference is defined per prefix and the adjacent candidates share the newer reference. The natural task has a single final reference per question. Keep these interpretations separate. Three seeds measure training variation only. Train for 15 epochs with AdamW at 0.001, batch size 32, selecting the epoch by development loss. The smoke configuration changes the model and training sizes for verification only.

## Source and test record

The parent is Mnemo v0.3.0 at `48f092f6f7fc039efe711a45c5cefd3b7815a97c`. Its `gemma_memory_lab` tree `18b8054cf8ee6ed8988089b0ace57c8eeafa021e` matches the original Gemma study at `a497edfae0b046f0049e95d12322dd88f70b691a`. The new package uses the same one-based decoder-block convention and final non-padding prompt token as [latent_forward.py](../../spark_e4b/latent_forward.py). The model identity stays pinned to [receipt.json](../../spark_e4b/receipt.json).

The Spark preparation script substituted YES and NO for the pair experiment, so its token IDs check those strings. Forced choice labels A through D are encoded independently. On the small CPU model, recorded outputs matched the corresponding Transformers hidden states. A cleanup test was corrected to allow hooks owned by Transformers and now verifies that both success and failure preserve the original hook set. Tests perturb future representations under all 14 methods and check that earlier forecasts stay unchanged.

Verification ran from `gemma_memory_lab` with Python 3.12.16, PyTorch 2.9.1+cpu, Transformers 5.15.0, NumPy 2.3.5, safetensors 0.8.0, tokenizers 0.22.2, Pydantic 2.13.4 and httpx 0.28.1. The following commands reproduce the local checks with fresh private paths and the same LoCoMo file.

```bash
umask 077
export PYTHONPATH="$PWD/../mnemo_luna"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
PRIVATE=$(mktemp -d)
python3 -m unittest discover -s belief -t . -q
(cd ../mnemo_luna && python3 -m unittest discover -s tests -q)
bash -n belief/run.sh && bash -n belief/spark.sh
bash belief/run.sh smoke "$PRIVATE/smoke"
bash belief/run.sh smoke "$PRIVATE/smoke"
python3 -m belief.raw --data "$LOCOMO" --out "$PRIVATE/raw"
python3 -m belief.pairs --data "$LOCOMO" --out "$PRIVATE/review"
```

LoCoMo SHA-256 was `79fa87e90f04081343b8c8debecb80a9a6842b76a7aa537dc9fdf651ea698ff4`. [Results](RESULTS.md) separate the engineering checks from real accuracy claims. The next decision depends on the [trained Spark evaluation](NEXT.md).
