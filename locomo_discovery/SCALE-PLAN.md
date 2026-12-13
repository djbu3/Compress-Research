# How to test whether the simpler method holds up

**Start with a human audit of existing evidence.** For a future replication, freeze the two comparisons below on 40 independent, previously unseen histories. If precision near one percentage point matters for the retrieval decision, choose 100 histories before looking at outcomes. These sizes assume new data with similar question density and lengths. The seven exposed LoCoMo histories do not supply additional independent samples through reordering, resampling questions or rerunning models.

This is a prospective design. No new data collection, human review, inference, hardware time or spending has been authorized or initiated for it. All figures below come from local logged results or explicit calculations. Regenerate [the calculation table](tables/report/scaling.csv) with [the analysis script](research/scaling.py).

```sh
cd /home/seokjoo/locomo_discovery
./run research/scaling.py
```

## Freeze before any new data

1. **Archive retrieval.** Preserve all turns and dates losslessly. Compare same-day adjacent pairs proposed by BM25 and reranked by the cross-encoder at width 32 (`lexpair32`) with hybrid anchors plus incident-pair scoring (`ce_lift`, timed as `hylift32`). Retain the 32 anchors, 1.5 penalty and clipping at 4. Keep `bm_pair`, `pair96` and `e5_spread` as secondary controls. Freeze the measured fallback tie behavior and record any later precision change as a separate variant. The primary metric is complete uncontested evidence in the 256-token rank prefix. Require at least a two-point improvement, a paired interval excluding zero and at most two points lost at five records to favor the more expensive ranker. Report uncertain results without declaring equivalence.
2. **Storage under a strict cap.** Run the existing event prompt once per new session with the same model, 640-token generation ceiling, seed 17 and deterministic decoding. Share each output between density, FIFO and diversity admission policies. Read only the prior deployed state and new session records. Re-encode the entire state after each step and require at most 1,000 text tokens, including date headers. Count vector keys separately in bytes. Freeze MiniLM plus BM25 for all three policies. The primary comparison is density minus FIFO on full-state support. Report retrieval at 256, first acquisition, later losses, conflicts and early versus late evidence. Carry the 3,000-token diversity arm only as an optional budget check.
3. **Preserve evaluation independence.** Freeze prompts, annotation instructions, candidate counts, state codec, splits, reference construction and exclusions before scoring. Keep questions and all reference ledgers out of construction. Score each conversation equally and retain question-level traces. Report clustered intervals and both wins and losses, including negative foils separately. Check performance for same-day versus cross-day evidence. These outcomes concern passage support. Answer accuracy and downstream inference latency remain unmeasured.

The two arms address different deployment choices. In the [observed chronology](tables/history_test/summary.csv), event density acquired 303 of 1,001 eligible positive questions immediately, ended with 151 supported and never supported 680. FIFO acquired 566 immediately, ended with 113 and lost 474 previously supported questions. High adjacent retention can coexist with poor admission. Density at 1,000 achieved 14.99% full support and 14.03% retrieved support by conversation. At that cap an admission or writer intervention deserves priority over further reranking.

## Precision for a fresh comparison

Each row uses seven [paired conversation differences](tables/report/paired.csv) in percentage points. For a nominal 95% interval half-width of one point, the planning count is the ceiling of (1.96 × paired sample SD)². The last column multiplies the SD by 1.5 as a stress case. Exact small-sample intervals, domain shift, multiple tests, reference error and correlated histories can widen uncertainty. These estimates do not guarantee statistical power.

| Comparison | Mean difference | Paired SD | New histories for ±1 | With larger SD |
|---|---:|---:|---:|---:|
| Hybrid lift minus lexical pairs at 256 | +1.01 | 2.88 | 32 | 72 |
| Hybrid lift minus dense pair 96 at 256 | +0.59 | 1.70 | 12 | 25 |
| Lexical pairs with CE minus BM25 pairs at 256 | +10.63 | 3.81 | 56 | 126 |
| Density minus FIFO, full | +3.58 | 3.93 | 60 | 134 |
| Density minus FIFO at 256 | +4.02 | 3.25 | 41 | 92 |
| Density minus diversity, full | +0.63 | 2.38 | 22 | 50 |

At 40 histories the approximate half-widths for the two primary comparisons are 0.89 and 1.22 points. At 100 they are 0.57 and 0.77. The current seven-history bootstrap interval for lift minus lexical pairs spans −1.17 to +2.74. Even the direction is uncertain.

## What ran on the Spark

Seven histories supplied 202 updates and 1,489 question strings. The [writer log](logs/writer_test.log) shows 146.66 seconds to initialize and 384.33 seconds for the cold two-writer job. [Batch charges](tables/report/writer.csv) sum to 83.19 seconds for event and 154.43 seconds for atomic. [Maintenance](tables/report/maintenance.csv) was 223,429 and 244,754 input plus output tokens respectively, including cached inputs. Neither writer used a verification model. The event writer had zero non-stop finishes. The atomic writer had 12. These are batched measurements across independent sessions. Session latency in a serial conversational service remains unknown.

The [main neural run](logs/neural_test.log) took 181.99 seconds, [matched controls](logs/extend_test.log) 173.39, [cap completion and chunking](logs/gpu_cap_chunk.log) 64.62 and 146.65, [warm measurements](logs/live.log) 92.83 and [archive timing](logs/serve.log) 16.83. Adding these stage durations to the cold writer job gives 17.68 minutes of logged intervals. This sum excludes prior archived generations, CPU analysis, transfers, annotation and startup outside each timer. Cache completion reused earlier model outputs. Do not use the sum as an end-to-end rerun estimate.

| Raw archive ranker | Support at 256 | Median / p95 ms | Mean CE input tokens | Persistent MiB for 10,000 similar states |
|---|---:|---:|---:|---:|
| BM25 pairs | 52.44% | 0.16 / 0.18 | 0 | 788 |
| Lexical pair 32 | 63.08% | 10.07 / 11.71 | 2,976 | 788 |
| E5 spread | 57.74% | 2.86 / 3.21 | 0 | 5,439 |
| Hybrid lift 32 | 64.08% | 28.69 / 33.84 | 6,817 | 5,439 |
| Dense pair 96 | 63.49% | 31.63 / 37.28 | 8,271 | 5,228 |

[Live measurements](tables/report/live.csv) used 1,489 warm requests for each lexical pair method and 140 for each other row. The samples differ. [Persistent state estimates](tables/report/systems.csv) include body and stored vector keys, excluding temporary indexes and shared model weights. At the 1,000-token event cap MiniLM hybrid averaged 42,975 bytes. Its binary-key variant used 6,460 bytes and scored 13.98% versus 14.03%. Time the binary variant independently before assuming any serving speedup.

## Resource scenarios, unrun

Scale at the observed mean sessions and questions per history. The writer includes one cold start. Its range applies the fastest and slowest observed batch times per session to every update, including the last partial batch. This is a sensitivity range. Single-user batch size one could be slower. Ranker costs use observed serial warm mean service times. Model and index loading, validation, queueing, source preparation and reference creation need separate allocation.

| Task | 40 histories | 100 histories |
|---|---:|---:|
| Sessions and requests per ranker | 1,154 and 8,509 | 2,886 and 21,271 |
| Event writer input plus output tokens | 1.28 million | 3.19 million |
| Event writer minutes, central and range | 10.4 (8.2–23.7) | 22.3 (16.8–55.6) |
| Three capped admission passes, CPU minutes | 0.49 | 1.23 |
| Three capped retrieval passes, minutes assuming density timing | 0.60 | 1.49 |
| Two primary archive rankers, minutes | 5.59 | 13.97 |
| Their CE input tokens | 83.3 million | 208.3 million |
| All five archive rankers including those two, minutes | 10.57 | 26.42 |

The writer logged 4.26 GiB of loaded weights and 6 GiB of reserved KV cache. The neural sweep's maximum logged PyTorch allocation was 490 MiB. Neither number bounds whole-system peak memory. Measure host and accelerator use during cold start and concurrent service before increasing concurrency. There is no measured power trace for these jobs. A future trial should record wall power and idle baseline over matching intervals, report joules per request, and test a cold start plus concurrency 1 and 4 with fixed arrivals. No energy, electricity or cloud cost is inferred from hardware ratings.

## Why involve human readers

The [initial repeat reading](reread/checks.csv) and [additional comparisons](extension/checks.csv) disagreed on complete versus incomplete support in 22 of 490 system-question comparisons. The same questions appear across systems. These are correlated model judgments, with no independent human gold standard. A human check could distinguish missing witness annotations from false support caused by unresolved pronouns, report dates, contradictory statements or a partially satisfied conjunction.

If separately authorized, start with ten preselected positive questions per history and four systems, the two primary archive rankers and the two primary capped policies. Two independent readers should see only the premises and delivered passages in a randomized, method-blind packet, with direct evidence spans required. A third reader can adjudicate disagreements against the source after both labels are frozen. Separately inspect a fixed negative-foil sample and verify source reference validity. Keep original scores and publish human sensitivity separately. At an assumed 1–2 minutes per reader per positive card this is 53–107 reader-hours for 40 histories or 133–267 for 100, before training, negatives and adjudication. Measure actual throughput on the existing cards first.
