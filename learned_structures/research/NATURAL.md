# Argument binding on natural sentences

**The synthetic-trained extractor failed the transfer criterion in each of four fits.** The registered primary fit oriented 100 of 288 directed parent links correctly, compared with 225 for a frozen kinship cue. Incorrect bindings remained frequent even among structurally valid predictions. The evidence does not justify a bigger training run on this objective alone.

## What was actually transferred

[The frozen evaluation](../FINAL.md) tests a single writer component on 288 English Wikipedia sentences from [FewRel](https://aclanthology.org/D18-1514/). Exactly two target spans in each sentence have names replaced and prefixed with @. The model sees the sentence and must give the child and parent in that order. Each sentence is rendered twice with the names interchanged. Success here requires both endpoints, irrespective of the relation tag and status. Scoring the relation as well is a separate diagnostic. No reference graph, evaluation question or natural label enters the model. The model can see which two spans were marked. Only the scorer sees the source PID and assigned roles.

Each of P22, P25 and P40 contributes 48 child-first and 48 child-second sentences. The target is child → parent, so P40 reverses the supplied head–tail convention. The source-pair and masked-text deduplication rules, sampling hashes and controls are in the [transfer plan](../transfer/PLAN.md). This experiment uses the public labeled examples as a reserved domain for synthetic training. It is separate from FewRel's official few-shot task. Actual personal dialogue, unknown pair boundaries, relation discovery, retention and retrieval of multiple facts remain unvalidated by this experiment.

## Frozen comparisons

All rates are percentages, except the last two columns. Brackets indicate 95% intervals. Child first and child second each use 144 sentences. The last column gives sentence wins and losses against the cue, with ties omitted.

| System | Direction [95%] | Child first | Child second | Difference from cue in points [95%] | Wins / losses |
|---|---:|---:|---:|---:|---:|
| First mention is child | 50.00 [50.00, 50.00] | 100.00 | 0.00 | −28.13 [−32.29, −23.96] | 5 / 86 |
| Unfitted kinship cue | 78.13 [73.96, 82.29] | 96.53 | 59.72 | reference | — |
| Handwritten synthetic parser | 64.58 [59.72, 69.44] | 85.42 | 43.75 | −13.54 [−18.75, −8.68] | 11 / 50 |
| Nearest template | 28.13 [23.26, 33.33] | 17.36 | 38.89 | −50.00 [−56.60, −43.40] | 25 / 169 |
| Linear | 46.53 [43.75, 48.96] | 2.08 | 90.97 | −31.60 [−36.81, −26.39] | 54 / 145 |
| Pooled CNN | 19.79 [15.97, 23.96] | 0.00 | 39.58 | −58.33 [−63.89, −52.78] | 19 / 187 |
| Transformer | 46.88 [44.44, 49.31] | 1.39 | 92.36 | −31.25 [−36.46, −26.04] | 57 / 147 |
| **ptrMask, 17, .012** | **34.72 [29.51, 40.28]** | **20.83** | **48.61** | **−43.40 [−50.35, −36.46]** | **33 / 158** |
| ptrMask, 17, .006 | 23.61 [19.10, 28.13] | 4.17 | 43.06 | −54.51 [−61.11, −47.92] | 30 / 187 |
| ptrMask, 53, .012 | 33.33 [29.17, 37.50] | 3.47 | 63.19 | −44.79 [−50.69, −38.89] | 37 / 166 |
| ptrMask, 53, .006 | 16.32 [12.15, 20.49] | 11.11 | 21.53 | −61.81 [−67.71, −55.90] | 14 / 192 |

All four trained copy fits fail each of the three registered conditions. Their overall scores are below 50%, every paired interval against the cue is negative, and none clears 50% in both directions. The prespecified primary fit is seed 17, rate .012. The four fits average 27.00% on the same examples. They vary initialization and training rate. All four share one corpus. Other neural controls use seed 17, rate .012.

The Transformer got 133/144 when the child appeared second, but just 2/144 when the child appeared first. A test dominated by parent-before-child language could make this orientation bias look successful. Source PID composition alone cannot explain the result under this sampling protocol.

## What went wrong

| System | Correct direction | Valid but reversed | Missing endpoint | Self-edge | Correct among valid | Directed parent tag correct |
|---|---:|---:|---:|---:|---:|---:|
| First | 144 | 144 | 0 | 0 | 50.00% | — |
| Cue | 225 | 63 | 0 | 0 | 78.13% | — |
| Hand parser | 186 | 102 | 0 | 0 | 64.58% | 186 |
| Nearest template | 81 | 84 | 123 | 0 | 49.09% | 1 |
| Linear | 134 | 146 | 0 | 8 | 47.86% | 0 |
| Pooled CNN | 57 | 59 | 149 | 23 | 49.14% | 9 |
| Transformer | 135 | 140 | 10 | 3 | 49.09% | 11 |
| **ptrMask, 17, .012** | **100** | **93** | **44** | **51** | **51.81%** | **13** |
| ptrMask, 17, .006 | 68 | 58 | 149 | 13 | 53.97% | 9 |
| ptrMask, 53, .012 | 96 | 94 | 56 | 42 | 50.53% | 3 |
| ptrMask, 53, .006 | 47 | 79 | 2 | 160 | 37.30% | 8 |

The first four numerical columns partition all 288 sentence units. A missing endpoint means at least one question-mark placeholder, including two missing endpoints. A self-edge repeats one bound name. Every invalid attempt counted as a failure. A placeholder is an unsupported endpoint choice, without an explicit confidence-based abstention policy. The conditional rate on valid outputs is descriptive only. The last column requires the correct endpoints and the canonical parent class. The cue and first-mention baselines are explicitly told to emit the parent class. The general hand parser defaults to parent in the absence of its other known triggers. No statement status is required or validated by FewRel.

**Bound on a simple repair.** Even if an oracle fixed all 95 malformed outputs in the primary fit, while leaving its 93 reversed endpoints unchanged, accuracy could reach only 195/288 or 67.71%. That is 30 fewer successes than the lexical cue. Constraining both endpoint choices to different marked mentions cannot by itself close the gap unless the change also affects already valid but reversed edges. This bound is specific to fixed valid predictions in the primary fit. For 17 at .006, the analogous limit is 79.86%.

| System | P22 father | P25 mother | P40 child |
|---|---:|---:|---:|
| Cue | 75.00% | 83.33% | 76.04% |
| ptrMask 17, .012 | 36.46% | 31.25% | 36.46% |
| ptrMask 17, .006 | 27.08% | 21.88% | 21.88% |
| ptrMask 53, .012 | 34.38% | 34.38% | 31.25% |
| ptrMask 53, .006 | 14.58% | 23.96% | 10.42% |

Every system produced the same endpoint correctness for both renamings of every sentence. Joint success therefore equals direction accuracy, with zero single-rename successes. This is a weak robustness check. The neural tokenizer in [policy.py](../policy.py) collapses both name tokens to the same marker. Matching the two positions under a new rendering is expected by construction. Renaming does not change the roles or alter a syntactic cue.

## Confidence and reliability

Paired percentile intervals use 10,000 draws with seed 871332. Each draw resamples 48 original keys with replacement separately in each of the six PID-by-order strata after averaging the two renamings. We held stratum counts fixed, which explains the zero width of the first-mention interval. The estimates may share linguistic patterns or individual people. The intervals do not reflect uncertainty across future training sets or unobserved annotation errors.

An AI reader separate from the model implementation [audited 30 anonymized sentences](../transfer/README.md) before model selection ended. Only anonymized text was available during that reading. The reader judged 23 links directly supported, five plausible under additional assumptions about shared parents and two unresolved. All 28 inferred directions agreed with the source. No test label was changed. In a post hoc check restricted to the 23 directly supported items the cue got 21 correct, the primary fit 10, the other fits 6, 6 and 3 respectively in the table order. With so few items this is a sensitivity check only. No human adjudication took place.

I independently read all eleven [frozen trace files](../results/final-few/) after the completion marker. I joined the 6,336 saved predictions to the sealed records by sentence key and renaming variant, reconstructed orientation and typed correctness directly from the endpoint tuples, rechecked missing names and repeated mentions, and recomputed stratified paired intervals, per-direction and per-PID rates, and paired wins and losses. All reported summaries matched. No model was run in the audit. In [the scoring code](../final.py), the cue's labels are computed before the timing block. Its recorded milliseconds exclude the cue computation and cannot support a speed comparison.

**Next discriminating test.** A new blinded corpus should test an explicitly constrained two-way binding head against the same cue under matched lexical coverage. Independently vary kinship paraphrase, surrounding names and inter-mention distance with the same relationship. The present transfer data expose failure but cannot identify which of these factors caused it.
