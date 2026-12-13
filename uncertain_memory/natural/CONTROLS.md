# Frozen language controls

The [single launcher](../controls.py) consumes 264 reports from [the text manifest](../stimuli.json) in manifest order. Model calls see text alone. The ID only joins a saved output to a report. Each input contains exactly two marked participants. The same program handles full and incomplete texts. No condition-specific instructions, training or fine-tuning were used. The [log](../logs/controls.log) records the input digest, program digest, prior checkpoint digest, loaded package versions, per-stage times and aggregate usage.

## Deployment decisions

| Method | Direction, type and status | Confidence field |
|---|---|---|
| hand | Study 7 [grammar](../../learned_structures/policy.py), unchanged. If it cannot find a recognized mentor or partner word it defaults to kinship. | null |
| tiny | Study 7 [ptrMask](../../learned_structures/pointer.py), training seed 17 and learning rate 0.012. It predicts mention positions, signed status and a role using its trained copy channel. Missing positions remain a question mark and self-loops remain invalid. Non-kin keys preserve the original predicted lowercased surface token, including unsupported names or punctuation. | Product of the two winning mention-head probabilities before validity checking. |
| cue | Study 7 [kinship heuristic](../../learned_structures/transfer/cue.py), given two marked mentions. Outputs the chosen child first with type parent and positive status by convention. It always assumes this task is kinship, including when that assumption fails. | null |
| nli | Frozen [cross-encoder/nli-deberta-v3-xsmall](https://huggingface.co/cross-encoder/nli-deberta-v3-xsmall/tree/a150876415327c80daeff35ca6f68f5ed8cf5c24). Zero-shot comparison of opposed natural-language hypotheses on a CPU. The two positions are supplied, so malformed binding is impossible. | Entailment probability of the winning direction divided by the sum for both directions at the winning relation and chosen status. |

The archived writer used explicit time metadata. Hand, tiny and cue now use the same case-insensitive literal match for January or April. Exactly one distinct matched spelling supplies the month. Missing or ambiguous matches yield unknown. This is a provided calendar parser. The NLI arm has to infer the month by its own two hypotheses. Interpret time accuracy with this difference in mind.

Both confidence scores are uncalibrated. The tiny score assumes independent heads and can be large when the two chosen positions coincide. The NLI ratio is a forced preference between directions for a fixed role. A high ratio is possible even when both entailment probabilities are low. Neither score estimates the probability of the entire fact being correct. The NLI output also contains the winning entailment probability and the best role before abstention.

## NLI decision rule

Each text has the @ marker removed while keeping the two names and other words. Compute class probabilities by softmax in the order contradiction, entailment, neutral. The first five hypotheses, in storage order, are “The claim is confirmed.”, “The claim is only a possibility.”, “The claim is denied.”, “This concerns January.” and “This concerns April.” For status take the highest entailment among the first three. For month take the higher entailment among the final two and emit unknown if its winning class is not entailment.

For the ordered first and second names U and V, the next three claims are “V is the mentor of U”, “U chose V as a partner” and “U is a child of V”. Next exchange U and V for the last three. The predicted status selects a common prefix, empty for yes, “It is possible that” for maybe and “It is not true that” for no. End every hypothesis with a period. Return the endpoints and role of the highest entailment among these six. Emit unknown for the role alone when that best hypothesis has contradiction or neutral as its highest probability. The class threshold and scoring rule were fixed before any scores were viewed. This generic rule has no explicit alias dictionary. Uncertainty about status can also propagate to the choice of role. Status and month are deliberately coarse tests.

The [saved controls](../results/controls.json) are nested by method and ID. The field nli_scores contains all eleven probability triples in the order above. The approved interpretation of positive, potential and denied observations corresponds to yes, maybe and no. Endpoints use bare names without @. Neural inference uses CPU evaluation mode with gradients disabled and no truncation. Input pairs are stably sorted by combined character count to reduce padding and restored to their original order. Equal scores break toward the first option in the specified order.

## Reproduction

Run from the Study 8 directory alongside the prior study. The relative paths to the old Python source, checkpoint, freeze manifest and inherited tokenizer must remain in place. Only the writer is evaluated. The original loader restores both modules using weights-only loading. Its checkpoint SHA-256 is verified against the preceding lock. The CPU harness sets one thread per math library. Torch inference seed is 17. The NLI directory defaults to `$HOME/.cache/uncertain8/nli`, configurable through `NLI_CACHE`. [The checksum list](../logs/controls-model.sha256) identifies all local NLI files needed for the run. The Transformers loader uses only the local checkpoint and tokenizer, rejects remote code and requires safetensors.

```bash
here="$PWD"
(cd "${NLI_CACHE:-$HOME/.cache/uncertain8/nli}" && sha256sum -c "$here/logs/controls-model.sha256")
/usr/bin/time -f 'wall_s=%e cpu_s=%U sys_s=%S rss_KiB=%M exit=%x' ./run controls.py > logs/controls.log 2>&1
```

Use a separate copy for replay to preserve the timing log. If the prediction file exists, recomputed output must agree byte for byte or the script stops without replacing the predictions. Different library builds and CPUs can produce slightly different logits.

## Measured cost

The combined process took 125.27 seconds wall, 96.42 seconds user CPU and 28.75 seconds system CPU with 707,512 KiB peak resident memory. This was a one-time frozen inference job suitable for caching. The NLI encoder has 70,831,107 parameters. Its 2,904 hypothesis pairs contained 79,204 nonpadding input tokens including special tokens and repeated premises. The longest was 56 tokens. Batch size was 24. The tagger used batches of up to 64. These elapsed times include assembling outputs and confidence fields.

| Phase | Seconds for all 264 reports | Amortized ms per report |
|---|---:|---:|
| Study 7 imports and loading | 1.870 | — |
| Hand parser | 0.00472 | 0.0179 |
| Direction cue | 0.00334 | 0.0126 |
| Tiny writer | 0.04394 | 0.1664 |
| NLI imports and loading | 2.954 | — |
| NLI status and month | 50.072 | 189.67 |
| NLI full inference including status and month | 119.707 | 453.43 |

The NLI total includes tokenization, both inference stages and decoding. Script startup, final serialization and interpreter shutdown contribute additional wall time. PyTorch 2.7.1+cpu and Transformers 4.53.3 were installed on the measurement host. No generated text or downstream answers were produced by these controls.

## Correction record

The first serialization passed Study 7 tuples in source, role, destination, status order into a function expecting source, destination, role, status. This swapped role and destination on both the hand and tiny systems. Study 8 retained the [first version and outputs](../retired/controls/) as invalid for those systems. The [initial timing log](../logs/controls.log) refers to the initial implementation. Use the [corrected predictions](../results/controls.json) for evaluation. Their SHA-256 is `9bf30ae76733985883aee4d347fbf489cf201fc81aaef038b050817f21e98147`.

The corrected adapter in [controls.py](../controls.py) unpacks all four fields explicitly and checks that every endpoint is one of the visible mentions or a missing value. The [repair script](../controls_repair.py) repeats inference for the cheap controls and checks every corrected field, including role conversion, against the 528 original hand and tiny results after reversing the faulty mapping. All 528 checks passed. It verifies the cue and copies the unchanged NLI output from the first run. There was no NLI rerun or label-based correction. The [second run](../logs/controls_repair.log) cost 2.78 s wall and 340,616 KiB peak. The corrected warm parser and tiny writer times for 264 inputs were 0.00639 and 0.02421 seconds. The second run also spent 0.00544 s checking the cue.

```bash
/usr/bin/time -f 'wall_s=%e cpu_s=%U sys_s=%S rss_KiB=%M exit=%x' ./run controls_repair.py > logs/controls_repair.log 2>&1
```
