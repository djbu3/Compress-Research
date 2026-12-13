# Additional LongMemEval-S cross-encoder transfer

**Use individual chunk reranking for a 256-token prefix.** When a cross-encoder is available, ten lexical candidates were enough to reach 58.0% session coverage and 30.9% complete marked-message recovery. Scoring 32 individual chunks yielded 57.5% and 31.8%. The more expensive neighbor promotion and adjacent-pair approaches lost ground at this cutoff. Under 1,000 tokens, neighbor promotion preserved more entire marked messages at the expense of session coverage. The preferred method therefore depends on what the budget must retain.

This was an exploratory addition after the [initial study](REPORT.md). The same 488 histories and 459 non-abstention questions were reused. The [additional protocol](CE_PROTOCOL.md) fixed methods before new model results. The inputs and judgments overlap with earlier work, and the test does not measure QA accuracy. All methods had access to full-history indexes. Qwen token caps apply only to the delivered evidence.

A [follow-up control](ENDPOINTS.md) holds the Pair32 ranking fixed and varies which chunks are returned.

## Measured comparison

Session All requires some text from each gold session. Partial is the mean fraction of target sessions found. Marked All requires all pieces of every annotated message. The three measures use the 459 eligible queries. CE tokens include the question and encoder special tokens for each scoring call, averaged over all 488 histories before padding. Audit support counts are from the 19-case masked reading.

| Method | Session All at 256 | Partial at 256 | Marked All at 256 | Supported | Session All at 1,000 | Marked All at 1,000 | Mean CE tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BM25 | 55.99% | 71.42% | 27.23% | 10/19 | 81.92% | 54.25% | 0 |
| Single10 | 57.95% | 75.06% | 30.94% | — | 82.57% | 54.47% | 1,110 |
| Single30 | 57.52% | 75.36% | 31.81% | — | 88.02% | 62.96% | 3,343 |
| Single32 | 57.52% | 75.36% | 31.81% | 12/19 | 88.24% | 62.96% | 3,564 |
| Single96 | 56.86% | 75.49% | 31.81% | 12/19 | 88.45% | 64.05% | 10,710 |
| Pair32 | 35.73% | 61.79% | 17.86% | 9/19 | 76.91% | 62.31% | 6,597 |
| Pair96 | 35.73% | 62.20% | 18.30% | 9/19 | 78.21% | 65.14% | 19,742 |
| Lift10 | 48.15% | 69.45% | 25.27% | 9/19 | 80.17% | 63.18% | 4,460 |
| Lift32 | 49.02% | 70.49% | 26.80% | 11/19 | 84.75% | 69.93% | 14,488 |
| Max32 | 40.31% | 65.05% | 20.92% | — | 79.30% | 65.14% | 14,488 |

The [full tables](CE_TABLES.md) include Pair30, five record cutoffs, four token caps, workload counts and [paired intervals](runs/test_ce/ce_paired.csv). A dash denotes no semantic review of that method. All scoring uses the same dated, attributed chunks and terminal LF. Each body is at most 96 Qwen tokens. A chunk can be part of a message.

## Ranking and tail handling

Single32 uses raw CE logits for the first 32 BM25 chunks. Pair32 builds an independent BM25 index of adjacent within-session pairs, reranks its first 32 pairs by raw logits, then expands the pairs in chronological order, discarding duplicate records on first occurrence. Earlier stored positions break ties. Untouched candidates keep lexical order after the scored segment, through lexical position 96. Unscored pairs are expanded in that same way. The longest returned prefix was 20 records across all budgets. The retained lexical tails sufficed to check every next-record overflow.

Lift32 scores 32 BM25 chunks and each distinct edge incident to them. With anchor score p and pair score v it offers the other endpoint `v - 1.5 - min(4, max(0, p-v))`. Each endpoint retains the maximum available proposal or eligible standalone score. Lift10 uses ten anchors. Max32 drops the discount. There is no iterative propagation. The lexical tails for these three methods use individual chunks, skipping any already promoted. No query labels enter the ranker.

## Paired evidence and failures

- Against BM25, Single32 gained 1.53 percentage points in Session All at 256, with a descriptive 95% interval of −2.40 to +5.23, and gained 4.58 in Marked All, with an interval of +1.09 to +8.06. [Paired differences from BM25](runs/test_ce/paired.csv)
- Against Single32, Lift32 had zero new complete session sets and lost 39, a difference of −8.50 points (−11.33 to −5.88). Marked All lost 5.01 points (−7.63 to −2.61). At five records, Session All was 71.68% versus 79.96%. Against Single96 at 256, Lift32 lost 7.84 points in Session All (−10.46 to −5.23).
- At 256, Lift10 lost 9.37 points in Session All to Single30 (−12.42 to −6.54). It used 26.44 CE calls per query on average versus 30, while processing 4,460 versus 3,343 CE tokens. Longer paired inputs make the call count an incomplete workload measure.
- At 1,000 tokens, Lift32 gained 6.97 points in Marked All over Single32 (+3.70 to +10.24), with 46 gains and 14 losses. Session All declined 3.49 points (−5.23 to −1.96). The same tradeoff appeared against Single96. These paired intervals use 2,000 question resamples with seed 17 and no multiplicity adjustment. Session reuse can induce dependence.
- In the 294 questions requiring multiple sessions, Session All at 256 fell from 37.76% for Single32 to 24.83% for Lift32. For one-session questions, the corresponding rates were 92.73% and 92.12%. The [post-hoc composition check](runs/test_ce/ce_composition.csv) found similar mean returned counts of 2.23 and 2.24 chunks, but 1.48 and 1.32 distinct sessions. Pair32 returned 2.27 chunks covering 1.06 sessions, with 93.9% of deliveries confined to one session. This concentration helps explain the poor multi-session result. [Strata](runs/test_ce/strata.csv)

## Masked check

The same AI reviewer who wrote the [premises](offline/facts.txt) and read the previous experiment rated 64 distinct method-masked texts, corresponding to 133 case-method outcomes. No conflict labels were assigned. The [manual decisions](ce_transfer/audit/labels.txt) were frozen before opening method-level tables. The assessment is small and has no independent human replication. A gap of one case does not support a clear semantic ranking.

The [audit outcomes](ce_transfer/audit/results.csv) include examples where full message recovery is overly strict. Single32 provided 12 complete premise sets, while only seven cases had all marked messages. An excerpt can contain a required detail even when the rest of a long answer is missing. Conversely, location hits can omit the relevant detail. Borderline cases included a lens used on a trip with no stated acquisition or newness, and an assistant congratulating a shopping find without explicitly establishing payment. Those were rated incomplete.

## Runtime and integrity

The shared [NVIDIA GB10 job](ce_transfer/gpu.json) scored the union of 95,172 required question-passage slots in **69.91 s** from Python start through the last batch. The model was the existing [MS MARCO MiniLM-L6-v2 checkpoint](https://huggingface.co/cross-encoder/ms-marco-MiniLM-L6-v2/tree/233902d25c440f23af6f7d6e94d2946bac0bee0a), using float16 and SDPA. Load took 0.98 s, tokenization and item construction 20.85 s, and synchronized forward plus score transfer 34.24 s. The run processed 15,145,658 unpadded CE tokens and 15,690,004 padded slots in 509 batches, peaking at 563,943,424 bytes of PyTorch device allocation. These are aggregate measurements. The job shares score slots across arms and cannot identify standalone per-method GPU latency or include host transfer and Docker startup.

One CE passage exceeded the limit. In case 384, the pair of zero-based chunks 428 and 429 had 519 CE tokens including query and special tokens. The passage side was shortened for scoring to fit 512. It participated in Pair30, Pair32, Pair96, Lift10, Lift32 and Max32. Returned Qwen text remained intact. At the 256 cap the case's Session All was one for every method. [Diagnostic log](logs/ce_stats.out)

On a single CPU core, building the chunk lists and lexical shortlists took 428.39 s, exporting 1.71 s and applying all 11 methods with exact shared prefix counting 90.34 s. Primary and supplemental scoring took 8.89 s and 15.36 s. The [four extension tests](logs/ce_tests.out) passed. All 488 BM25 prefix traces matched the earlier run. The [additional checks](logs/ce_verify.out) covered all 48,312 budget points structurally, including 495 re-tokenizations and 220 next-overflow checks on five fixed histories. The code made no QA-generation or model-judge calls. [Replay commands](CE_REPLAY.md)
