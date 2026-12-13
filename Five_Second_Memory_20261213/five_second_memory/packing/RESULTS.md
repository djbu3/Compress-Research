# Storage and delivery are separable in this grammar

The best byte layout and the best textual layout differed. With BM25 held fixed on decoded text, **every one of the ten storage interventions left every query ranking, prefix cost and evidence grade unchanged.** Changing the delivered representation affected evidence recovery. A shorter delivery recovered mainly one-hop evidence. Allowing splits inside ranked events helped mainly on temporal examples. Neither intervention recovered any multi-hop questions at 80 tokens in the replication.

These are development controls on generated histories. No hidden split was accessed by this code. Complete preservation here means exact recovery of distinct signed, dated propositions throughout chronological updates. Only the two quotation controls retain duplicate multiplicity. No hard storage cap, learned parameters, inference calls, QA answers or future knowledge. The apparent benefits depend on a fixed reversible decoder for the known grammar.

## Four-graph screen

See [the preregistration](PLAN.md), [predictions](plan.tsv) and [full ledger](dev.csv). Each row has one prespecified contrast. Values for storage outcomes are percentage changes. Retrieval and ceiling changes are percentage points. The ceiling means that some full sufficient route fits in 80 tokens with ideal ordering. B80 means the ranker actually delivered one such route in its affordable prefix. Each row averages 40 demands in two wordings per graph. A successful diagnostic prediction can demonstrate a failure.

| ID | Change against named comparator | Predicted endpoint | Observed change | B80 change | Target met |
|---|---|---|---:|---:|---|
| P01 | Tuples vs sentences, all quotes | text tokens | +2.88 | 0 | no |
| P02 | Deduplicate tuples vs all | UTF-8 bytes | −7.63 | 0 | yes |
| P03 | Carry repeated dates vs rows | text tokens | −43.89 | 0 | yes |
| P04 | Implicit confirmed status vs rows | text tokens | −8.25 | 0 | yes |
| P05 | Ordinal dates vs rows | text tokens | −19.13 | 0 | yes |
| P06 | Signed day changes vs ordinals | text tokens | −29.36 | 0 | yes |
| P07 | Date dictionary vs rows | text tokens | −37.82 | 0 | yes |
| P08 | Columns vs rows | compressed bytes | −17.56 | 0 | yes |
| P09 | Implicit status vs carried dates alone | compressed bytes | −4.43 | 0 | yes |
| P10 | Paid best of eight vs rows | compressed bytes | −17.48 | 0 | yes |
| P11 | Typed ISO delivery vs sentences | B80 | −0.94 | −0.94 | no |
| P12 | Ordinal delivery vs typed ISO | B80 | +3.44 | +3.44 | yes |
| P13 | Indivisible actor-day events vs atoms | ceiling | −38.75 | −5.31 | yes |
| P14 | Allow splits inside ranked events | B80 | +3.44 | +3.44 | yes |
| P15 | Score concatenated event vs best member | B80 | −0.31 | −0.31 | no |
| P16 | Actor-relation timelines vs atoms | temporal B80 | +1.25 | −1.88 | no |
| P17 | Factor shared timeline fields vs verbose timeline | ceiling | +16.25 | +0.94 | yes |
| P18 | Adjacent triples vs atoms | ceiling | −66.88 | −14.06 | yes |

All storage controls delivered 22.19% at B80 with a 100% exact ceiling. Mean final storage was 3,053.25 text tokens and 1,225.75 framed compressed bytes for deduplicated rows. Fixed columns used 2,970.75 and 1,010.50. Carrying dates and omitting confirmed status used 1,345.50 and 1,041.50. Both choices lie on the two-dimensional development frontier. The adaptive selector used 2,971.75 and 1,011.50. Its one-byte selector cost more than the best fixed layout on these histories. It took 0.917 ms/update on average compared to 0.205 ms for fixed columns. Full update cost includes prior-state decompression, parsing and compression. It scales with history size in this implementation.

P12's direct comparator is typed ISO delivery. Against ordinary sentence delivery on the four development histories, the difference was smaller at +2.50 points. P14 recovered some of the harm from indivisible events and still trailed ordinary atomic BM25 on those four histories. Neither intervention establishes a new state of the art.

## Twelve other development histories

The two treatments meeting the positive B80 lead rule were replicated. The [pooled results](replication.csv) use fractions and a paired standard error across histories. Both met the development replication criterion. The z ratios summarize data after screening and carry no confirmatory significance.

| Contrast | B80 before → after | Δ points ± SE | z | Plain Δ | Paraphrase Δ | One-hop Δ | Multi-hop Δ | Temporal Δ | Indirect premise Δ |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| P12 | 21.46% → 25.52% | 4.06 ± 0.56 | 7.29 | 1.67 | 6.46 | 13.33 | 0.00 | 1.25 | 1.67 |
| P14 | 17.71% → 20.52% | 2.81 ± 0.49 | 5.74 | 3.33 | 2.29 | 1.67 | 0.00 | 9.17 | 0.42 |

The remaining budgets clarify sensitivity. P12 gained 0.73, 2.50 and 6.77 points at 48, 128 and 256 tokens. P14 gained 2.81, 0.31 and 0.63. Each improved 11 histories and tied once at 80. Both used 3,037.08 stored text tokens and 1,235.17 framed bytes per history. Mean search time including ranking and construction of the prefix was 0.105 → 0.100 ms for P12 and 0.163 → 0.249 ms for P14, separate from index creation and experimental checks. These are short CPU timings with sequential runs and no randomized timing order. Small differences are noisy.

**Mechanism.** P12 kept the ordering and the ceiling at 100%. Changing the date notation moved 39 of 960 outputs across the budget without a single negative flip. In seed 4000, paraphrased question 3, the best possible one-hop witness dropped from 23 to 19 tokens. The required ranked prefix dropped from 83 to 67. It crossed 80 even though the question required only one fact. Reading ordinals as dates requires an agreed code. This is a lossless delivery result, with no evidence of human readability or language-model date comprehension.

P14 raised the ceiling from 64.79% to 100%. Only 27 of 960 actual outputs changed from failure to success. In seed 4000, plain temporal question 31, the cheapest whole-event witness cost 96 tokens. The atomic witness cost 41 and the split ranked prefix cost 60. The [prefix inclusion argument](PLAN.md) predicts no adverse flips on fixed concatenations with monotone evidence. Every P14 item respected that bound at all four budgets. The improvement is strictly limited to boundaries crossing a needed record. An affordable set may still be buried after many irrelevant records. These controls isolate packing and cannot establish whether a more sophisticated ranking policy would also benefit.

## Reproduction

The local preregistration was 9e5b0a4. All jobs used that packing source. [Command timestamps and project versions](logs/commands) and individual process logs accompany outputs. From the project root in the prepared environment, use a clean copy for fresh timing. Existing completed jobs are reused.

```bash
bash packing/launch smoke && bash packing/launch dev
for part in rep0 rep1 rep2; do
  bash packing/launch "$part" P12 P14 > packing/logs/$part.batch 2>&1 || { tail -8 packing/logs/$part.batch; exit 1; }
done
python3 packing/replication.py
```

The launch script runs each timed step serially under a seven-second timeout. Screening jobs took 1.44–2.19 s each including startup. Summed process wall time was 2.97 s for smoke and its report, 31.77 s for development and report, and 12.05 s for replication and reports. Maximum peak RSS was 164,356 KiB. All 30 timed commands exited successfully. Postprocessing the completed tables was outside these measurements. Diagnostic smoke includes deliberately repeated, denied and uncertain statements plus a two-of-three prefix example.

Per-item gzip JSON files are in the development and replication directories by comparison ID. Each stores the reference arm and treatment arm. Each history records its seed, graph family, per-update size, state digest, timing, item orders, prefix digests and complete and fractional judgments. The ranker never receives the reference paths. The evaluator replays exact propositions at every update and independently decodes each delivered 80-token prefix. Both decoders depend on the same known grammar. This does not validate unstructured semantic equivalence.
