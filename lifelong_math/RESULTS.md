# Results and decision frontiers

[Decision](FINDING.md) · [Interactive explorer](EXPLORER.html) · [All 496 configurations](tables/matched_frontiers.csv) · [Paired effects](tables/effects.csv) · [Experimental record](EXPERIMENTS.md)

LoCoMo results are macro percentages over seven exposed histories, with 1,001 positive questions. Full means complete support in the entire retained state. k counts decoded records. B counts retrieved tokens. Storage is independent of both. Paired intervals resample histories. They are pointwise descriptive intervals in a retrospective study.

## 1. Same search, different memories

All rows here use lexical retrieval over within-date pairs followed by at most 32 MiniLM cross-encoder evaluations. D is the preselected diversity rule and P is the original density rule. Hard limits are applied to every updated state. Uncapped entries can overflow 6,000. The digest, list and joint baselines at 1,000 use their own original capped writers.

| Memory | T | Full | k1 | k3 | k5 | k10 | k20 | B128 | B256 | B512 | B1000 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Digest 1k | 813 | 9.88 | 4.01 | 7.02 | 8.40 | 9.64 | 9.88 | 5.85 | 8.29 | 9.04 | 9.88 |
| List 1k | 998 | 9.03 | 4.84 | 7.37 | 7.98 | 8.82 | 9.03 | 7.30 | 8.52 | 9.03 | 9.03 |
| Joint 1k | 987 | 3.08 | 1.82 | 2.79 | 2.79 | 2.79 | 2.79 | 2.79 | 2.79 | 2.88 | 3.08 |
| Events P 1k | 998 | 14.99 | 8.86 | 13.05 | 13.70 | 14.30 | 14.57 | 13.78 | 14.40 | 14.57 | 14.68 |
| Raw D 1,000 | 998 | 7.68 | 6.00 | 7.25 | 7.46 | 7.46 | 7.68 | 6.52 | 7.46 | 7.46 | 7.68 |
| Atom D 1,000 | 997 | 10.48 | 6.51 | 9.75 | 9.95 | 10.37 | 10.37 | 9.95 | 10.37 | 10.48 | 10.48 |
| Event D 1,000 | 997 | 14.36 | 8.74 | 12.74 | 13.05 | 13.53 | 13.91 | 13.05 | 13.53 | 13.91 | 14.25 |
| Raw D 1,500 | 1,496 | 11.80 | 7.70 | 10.32 | 11.08 | 11.41 | 11.69 | 9.30 | 10.75 | 11.30 | 11.69 |
| Atom D 1,500 | 1,497 | 14.35 | 9.14 | 13.16 | 13.45 | 13.56 | 13.56 | 13.45 | 13.47 | 13.75 | 13.75 |
| Event D 1,500 | 1,497 | 20.61 | 10.76 | 17.33 | 17.57 | 18.74 | 19.33 | 17.58 | 19.02 | 19.33 | 19.71 |
| Raw D 3,000 | 2,997 | 24.65 | 12.83 | 20.19 | 21.28 | 22.88 | 23.41 | 17.39 | 20.95 | 22.22 | 23.19 |
| Atom D 3,000 | 2,998 | 27.45 | 13.50 | 20.04 | 22.58 | 23.67 | 24.18 | 22.58 | 23.76 | 24.18 | 24.29 |
| Event D 3,000 | 2,996 | 37.57 | 17.62 | 26.25 | 27.74 | 29.39 | 30.56 | 27.74 | 29.48 | 30.56 | 31.32 |
| Raw D 6,000 | 5,995 | 47.74 | 20.80 | 35.91 | 38.81 | 41.00 | 42.49 | 31.06 | 38.24 | 40.69 | 42.04 |
| Atom D 6,000 | 5,999 | 50.35 | 19.06 | 30.26 | 36.02 | 37.91 | 39.40 | 36.11 | 38.42 | 39.56 | 39.67 |
| Event D 6,000 | 5,621 | 64.24 | 25.02 | 40.00 | 43.25 | 46.20 | 48.59 | 43.44 | 46.69 | 48.61 | 50.25 |
| Patch | 6,912 | 53.51 | 30.71 | 39.45 | 41.84 | 44.22 | 45.41 | 37.78 | 42.07 | 44.42 | 45.52 |
| Joint | 14,071 | 63.66 | 20.95 | 33.24 | 38.27 | 42.78 | 46.86 | 35.13 | 41.66 | 45.71 | 47.88 |
| Events | 5,711 | 64.98 | 25.50 | 40.40 | 43.97 | 46.78 | 49.09 | 44.16 | 47.28 | 49.36 | 50.64 |
| Atomic | 10,495 | 80.14 | 22.80 | 40.56 | 48.50 | 53.41 | 57.55 | 49.56 | 54.59 | 58.28 | 59.15 |
| Dialogue | 17,907 | 99.54 | 28.31 | 51.73 | 60.89 | 69.87 | 73.40 | 48.46 | 63.08 | 71.15 | 74.19 |

[Fresh capped scores including separate negative rows](tables/capce.csv) · [Uncapped archived results](tables/prior.csv) · [Per-history matched contrasts](tables/prior_effects.csv) · [Capped paired comparisons](tables/ce_effects.csv)

With this retriever, events versus direct patch gained **11.47 points [7.57, 15.58]** in complete preservation and **5.21 [2.00, 7.67]** in 256 delivery. The stronger dense shortlist of 96 gives an 8.21-point event advantage [6.06, 10.28] there. Atomic trails raw by 8.49 points [4.62, 12.72] with lexical top 32 and by 3.21 [0.60, 5.66] with dense top 96. Varying the retriever changes the apparent representation gap. The original headline methods are reconciled in [BASELINES](BASELINES.md).

## 2. Storage, maintenance and query costs

Each text is reversibly encoded using the same length-prefixed DEFLATE format. T is serialized text tokens before DEFLATE. UTF-8 and Pack are body byte counts. Key bytes are additional. Write is mean billed generation plus verification tokens per session. CE is scored units per question. Efficiency divides endpoint percentage points by thousands of stored text tokens. The values measure the distribution of required evidence in this sample. They cannot be read as a count of distinct facts per kilobyte.

| Policy | T | UTF-8 | Pack | Keys | Total packed | Write | CE | Full / 1k | B256 / 1k |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Digest 1k | 813 | 3,835 | 1,764 | 0 | 1,764 | 2,341 | 12 | 12.15 | 10.20 |
| List 1k | 998 | 4,332 | 1,835 | 0 | 1,835 | 3,080 | 24 | 9.05 | 8.54 |
| Joint 1k | 987 | 3,627 | 1,313 | 0 | 1,313 | 4,407 | 32 | 3.12 | 2.82 |
| Events P 1k | 998 | 4,026 | 1,681 | 0 | 1,681 | 1,106 | 32 | 15.02 | 14.43 |
| Event D 1,000 | 997 | 4,091 | 1,865 | 0 | 1,865 | 1,106 | 32 | 14.39 | 13.57 |
| Event D 1,500 | 1,497 | 6,412 | 2,787 | 0 | 2,787 | 1,106 | 32 | 13.77 | 12.70 |
| Event D 3,000 | 2,996 | 13,927 | 5,474 | 0 | 5,474 | 1,106 | 32 | 12.54 | 9.84 |
| Event D 6,000 | 5,621 | 27,564 | 9,509 | 0 | 9,509 | 1,106 | 32 | 11.43 | 8.31 |
| Patch | 6,912 | 31,102 | 9,606 | 0 | 9,606 | 4,809 | 32 | 7.74 | 6.09 |
| Joint | 14,071 | 54,983 | 17,152 | 0 | 17,152 | 12,276 | 32 | 4.52 | 2.96 |
| Events | 5,711 | 28,042 | 9,620 | 0 | 9,620 | 1,106 | 32 | 11.38 | 8.28 |
| Atomic | 10,495 | 51,511 | 15,343 | 0 | 15,343 | 1,212 | 32 | 7.64 | 5.20 |
| Dialogue | 17,907 | 77,673 | 26,882 | 0 | 26,882 | 0 | 32 | 5.56 | 3.52 |
| Events dense | 5,711 | 28,042 | 9,620 | 271,872 | 281,492 | 1,106 | 96 | 11.38 | 9.06 |
| Atomic dense | 10,495 | 51,511 | 15,343 | 645,230 | 660,573 | 1,212 | 96 | 7.64 | 5.74 |
| Dialogue dense | 17,907 | 77,673 | 26,882 | 465,518 | 492,400 | 0 | 96 | 5.56 | 3.55 |

With identical packing, B1 costs 9,606 bytes versus 9,620 for events. A reduction in text tokens can vanish on disk. Normalized dialogue with a switch code costs 26,882 bytes, about 2.8 times the packed event stream. A 384-dimensional FP16 key takes 768 bytes. With the 96-unit dense alternative, event keys alone take about 272 KB. Query-side temporary structures are rebuilt from charged state. T excludes vectors because they are billed as actual bytes.

### Deployment measurements on the Spark

Warm, one query at a time, 56 queries per row. Load is the mean index and price preparation time after decoding. Search includes lexical scoring, tokenization, transformer scoring, ordering, expansion and context materialization. It excludes load, semantic evaluation and generation. The table compares single versus pair units at equal score-count upper bounds. Input tokens differ. Values are milliseconds except the CE token column and effect in percentage points.

| State | Single p50 | Pair p50 | Pair p95 | Pair load | Pair CE tokens | Pair Δ B256 and 95% CI |
|---|---:|---:|---:|---:|---:|---:|
| Digest 1k | 4.46 | 5.14 | 6.80 | 2.28 | 1,434 | +0.83 [+0.22, +1.48] |
| List 1k | 5.30 | 6.44 | 7.70 | 2.60 | 1,772 | -0.34 [-0.63, -0.09] |
| Joint 1k | 3.79 | 4.75 | 5.74 | 2.27 | 1,396 | -0.12 [-0.42, +0.17] |
| Events P 1k | 4.19 | 5.64 | 6.19 | 2.70 | 1,609 | +0.11 [-0.24, +0.48] |
| Raw D 1,000 | 4.56 | 5.07 | 5.62 | 2.35 | 1,250 | +0.23 [+0.00, +0.53] |
| Atom D 1,000 | 4.19 | 5.69 | 6.55 | 2.74 | 1,588 | +0.32 [+0.08, +0.62] |
| Event D 1,000 | 4.17 | 5.80 | 6.37 | 2.78 | 1,655 | -0.37 [-1.21, +0.43] |
| Raw D 1,500 | 6.42 | 7.03 | 7.85 | 3.57 | 1,928 | -0.19 [-0.77, +0.38] |
| Atom D 1,500 | 4.17 | 5.75 | 6.75 | 4.39 | 1,683 | +0.42 [-0.04, +0.86] |
| Event D 1,500 | 4.20 | 5.85 | 6.43 | 4.25 | 1,756 | +0.64 [-0.34, +1.63] |
| Raw D 3,000 | 7.71 | 12.19 | 13.59 | 6.75 | 3,663 | -0.61 [-1.33, +0.10] |
| Atom D 3,000 | 4.19 | 5.68 | 6.88 | 9.50 | 1,676 | +2.53 [+1.35, +3.84] |
| Event D 3,000 | 4.26 | 5.93 | 6.69 | 9.03 | 1,781 | +1.49 [-0.11, +3.21] |
| Raw D 6,000 | 7.61 | 12.49 | 14.23 | 13.66 | 3,796 | +2.00 [+1.34, +2.67] |
| Atom D 6,000 | 4.22 | 5.69 | 6.88 | 19.37 | 1,636 | +5.10 [+3.26, +6.92] |
| Event D 6,000 | 4.25 | 5.84 | 6.65 | 17.24 | 1,727 | +3.91 [+1.82, +5.80] |

For the uncapped speaker-switch archive the previous warm lexical-pair run measured 10.07 ms median and 11.71 p95. The previous dense pair run measured 31.63 ms for raw, 16.75 for events and 15.41 for atoms at the median. [Timing sources](inputs/tables/report/live.csv). The event lexical pair latency without a cap was not collected in that earlier run.

### Pareto frontiers

A row is dominated if another row is no worse in every listed dimension and strictly better on at least one, within 10⁻⁷ absolute numerical tolerance. Each frontier maximizes full and B256. Frontiers describe observed point estimates, including repeated policies and near ties. None proves statistical dominance. The example set below restricts the search to the common lexical pair ranker. Mean sizes here do not turn an uncapped method into a strict-budget method.

| Pair frontier | Packed bytes | Full | B256 |
|---|---:|---:|---:|
| JG_B | 1,313 | 3.08 | 2.79 |
| atom-density-1000 | 1,557 | 11.67 | 11.29 |
| event-density-1000 | 1,681 | 14.99 | 14.40 |
| event-prefix-1000 | 1,700 | 15.28 | 14.69 |
| event-neighbor-1000 | 1,758 | 15.37 | 14.59 |
| atom-density-1500 | 2,392 | 16.78 | 15.48 |
| event-density-1500 | 2,516 | 21.64 | 19.26 |
| event-prefix-1500 | 2,569 | 22.00 | 19.51 |
| event-neighbor-1500 | 2,587 | 21.91 | 19.88 |
| atom-density-3000 | 4,647 | 30.93 | 25.30 |
| event-density-3000 | 5,049 | 35.37 | 28.88 |
| event-neighbor-3000 | 5,067 | 37.62 | 30.17 |
| event-signed-3000 | 5,220 | 38.04 | 30.11 |
| atom-density-6000 | 9,052 | 48.20 | 36.06 |
| event-neighbor-6000 | 9,464 | 63.09 | 46.00 |
| event-density-6000 | 9,466 | 63.55 | 46.09 |
| event-signed-6000 | 9,470 | 64.31 | 46.84 |
| event_all | 9,620 | 64.98 | 47.28 |
| atom_all | 15,343 | 80.14 | 54.59 |
| switch | 26,882 | 99.54 | 63.08 |

The [uniform storage file](tables/matched_frontiers.csv) marks 22 rows on text size alone, 32 on UTF-8 plus keys, 35 on packed bytes plus keys and 153 when minimizing text, packed bytes, billed writer tokens, number of CE evaluations and presence of a dense query together. Use front_text, front_plain, front_wire and front_all respectively. The earlier front_bytes and front_compute mix native formats. [78 timed policies](tables/front_live.csv) additionally compare mean charged CE tokens and observed median latency. [2,170 payload checks](tables/payloads.csv) preserve the per-state sizes. Latency and CE count are distinct resource measures.

## 3. Hard-cap comparisons under the frozen singleton hybrid

Use the same arithmetic mean across the four caps within each history. Development used histories 26 and 30. Paired confidence intervals below are on seven other exposed histories, 20,000 draws, seed 971. Δ compares with diversity. No new rule passed the development gate.

| Events | Dev full | Dev B256 | Full | B256 | Δ full | Δ B256 |
|---|---:|---:|---:|---:|---:|---:|
| diverse | 43.23 | 34.81 | 34.19 | 25.94 | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| density | 42.37 | 33.67 | 33.89 | 25.77 | -0.31 [-1.77, +0.75] | -0.17 [-0.70, +0.26] |
| neighbor | 44.01 | 34.66 | 34.50 | 26.07 | +0.30 [-0.83, +1.31] | +0.13 [-0.75, +0.73] |
| prefix | 42.46 | 33.76 | 34.52 | 26.17 | +0.33 [-0.90, +1.42] | +0.23 [-0.25, +0.71] |
| linear | 41.87 | 32.75 | 33.14 | 24.68 | -1.05 [-2.39, +0.13] | -1.25 [-2.37, -0.22] |
| joint | 41.62 | 32.64 | 33.06 | 24.01 | -1.14 [-3.20, +0.82] | -1.93 [-3.94, -0.16] |
| signed | 42.52 | 33.37 | 33.12 | 24.25 | -1.07 [-2.63, +0.37] | -1.69 [-3.21, -0.37] |
| permuted | 40.68 | 31.79 | 32.28 | 23.73 | -1.91 [-3.24, -0.58] | -2.21 [-3.44, -1.04] |
| day | 39.70 | 30.13 | 30.98 | 22.47 | -3.21 [-5.34, -1.15] | -3.47 [-5.06, -1.90] |

Relative to the linear DP, signed adjacency changed mean B256 by −0.44 [−0.97, 0.03] with the hybrid, −0.52 [−1.35, 0.24] with E5 and −0.08 [−0.72, 0.56] with BM25. Exact optimization cannot correct a weak reward model. Prefix factoring alone saved 2.18% of uncapped event tokens and 4.37% of atomic tokens, while costing 1.42% more raw tokens on average. All decoded exactly. [Raw codec checks](tables/prefix_roundtrip.csv)

### Shared date versus line priorities

Twelve random priorities per history, averaged inside each history. Both store only what fits. Variable item costs and oversized groups can leave space unused.

| State and cap | Line full | Date full | Δ full | Line B256 | Date B256 | Δ B256 |
|---|---:|---:|---:|---:|---:|---:|
| event 1000 | 7.35 | 11.23 | +3.89 [+2.99, +4.67] | 6.69 | 9.49 | +2.81 [+1.85, +3.69] |
| event 1500 | 12.54 | 16.90 | +4.36 [+3.05, +5.46] | 10.75 | 13.53 | +2.78 [+1.35, +3.90] |
| event 3000 | 29.28 | 34.46 | +5.17 [+3.60, +6.75] | 22.81 | 25.31 | +2.50 [+1.12, +3.77] |
| event 6000 | 63.67 | 63.67 | +0.01 [-0.60, +0.64] | 42.87 | 42.66 | -0.21 [-0.49, -0.02] |
| raw 1000 | 3.16 | 4.95 | +1.79 [+0.51, +2.97] | 2.75 | 3.57 | +0.82 [-0.08, +1.65] |
| raw 1500 | 4.85 | 7.27 | +2.42 [+1.28, +3.52] | 3.94 | 4.92 | +0.98 [-0.06, +1.79] |
| raw 3000 | 10.58 | 15.18 | +4.60 [+3.26, +5.89] | 7.83 | 9.49 | +1.66 [+0.55, +2.70] |
| raw 6000 | 24.36 | 30.29 | +5.94 [+3.36, +8.47] | 15.61 | 17.32 | +1.70 [+0.21, +3.49] |

At raw 3,000, date priority used 2,793 tokens versus 2,996 for line priority. The random comparison supports a mechanism. The diverse content rule achieves 24.65% full and 19.15% B256 at that cap. The online curve predictor also missed its gate. Development reliability curves had mean absolute errors 2.22 and 3.44 points for raw date and singleton, versus 1.18 and 3.34 for linear. On events the corresponding errors were 2.30 and 2.55 versus 2.32 and 2.83. [Predictions](tables/pred_errors.csv). Under the expected date budgets event support exceeds raw at 1k and 3k. The empirical crossover is bracketed by 12k and 15k versus a 10k to 12k development prediction. [Curves](tables/break_even.csv)

## 4. What survived the timeline?

Acquired is support at the first eligible update. Historical is final support among initially supported cases with a subsequent update. Never means no eligible step ever supported the query. Lost means previously supported yet absent at the end. Never + lost + full = 100. Conflict at the endpoint is an overlapping flag. The documents can remain present while a newly arrived contradiction changes the judgment.

| 0 means uncapped | Acquired | Historical | Never | Lost | Conflict | Full |
|---|---:|---:|---:|---:|---:|---:|
| event all 0 | 62.16 | 99.47 | 34.67 | 0.34 | 0.75 | 64.98 |
| event diverse 1000 | 30.64 | 43.79 | 67.56 | 18.09 | 0.51 | 14.36 |
| event density 1000 | 30.00 | 45.26 | 68.02 | 17.00 | 0.73 | 14.99 |
| event diverse 1500 | 39.00 | 47.44 | 58.55 | 20.84 | 0.51 | 20.61 |
| event diverse 3000 | 53.26 | 65.93 | 44.11 | 18.32 | 0.56 | 37.57 |
| event diverse 6000 | 62.16 | 98.20 | 34.67 | 1.09 | 0.75 | 64.24 |
| atom all 0 | 78.08 | 99.86 | 19.75 | 0.11 | 0.88 | 80.14 |
| raw all 0 | 99.49 | 99.88 | 0.35 | 0.11 | 0.11 | 99.54 |

[Per-step E/M/C traces](tables/lifetime.csv) · [Loss attribution](tables/loss_mean.csv) · [Per-history results](tables/hold/by_history.csv) · [Failure examples](MECHANISM.md)

### Evaluation sensitivity

The 168 blind cards cover 56 questions across three policies. A secondary AI reading agreed on 161 binary judgments. On this sample, the first reader scored diversity, neighbor and signed at 16, 15 and 12 successes. The second scored 16, 17 and 13. The relative ordering of the first two flips. No human audit or new benchmark-wide independent relabeling was performed. All positive scores remain conditional on evidence quality. [Readers](tables/checks.csv) · [Design and adversarial controls](TESTBED.md)

The [additional regrade](tables/extra.csv) covers E5 joint and 96-singleton maxima outside the primary 496-row comparison. On uncapped events E5 joint delivered 52.24%. At a 6,000-token diversity cap E5 singles delivered 48.94%, with 297,838 bytes including keys.

The 334 eligible LoCoMo foil probes are separated in the negative rows of each summary. All four diversity event caps had 0% complete foil support under both the hybrid and lexical pair protocols. This is a narrow hallucination check. It does not measure the ability to abstain. No final answers were generated.

## 5. Other primary results

* [Signed delivery, controls and paired transfers](MECHANISM.md) covers the mechanism at fixed ranks, the mixture of gains and losses, the adaptive BM25 follow-up and the pair intervention. Full ten-cut scores are in [LoCoMo](tables/boolean_summary.csv), [LongMemEval-S](transfer/TABLES.md) and [HotpotQA](tables/hotpot_summary.csv).
* [Synthetic comparison](synthetic/README.md) includes exact optima, greedy, learning, uncertainty, runtime and the pair pruning control. At retrieval capacity three, optimizing delivery instead of storage gained 7.20 points delivered while sacrificing 12.38 points of storage support. A learned surrogate did not convincingly improve on simple shrinkage. [Robustness test](synthetic/TV.md).
* [Embedding geometry](tables/test/geometry_summary.csv) and [prediction checks](screens/README.md) document an actual pooling intervention and why cosine alone is unreliable for pricing compression.
* All simulation-only elapsed times in ranking summaries exclude query encoding. The first CPU pipeline is not a latency proxy for a deployed transformer. [Resource and scale estimates](SCALE-PLAN.md).
