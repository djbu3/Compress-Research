# LongMemEval-S transfer results

**Use plain BM25 as the baseline.** For a tight 256-token limit, short chunks found the most labeled sessions. Whole-message BM25 preserved more entire annotated utterances than short-chunk BM25. When full messages fit within a 1,000-token prefix, adding a selected assistant response's preceding user prompt improved complete marked-message recovery. This is the most defensible low-cost addition at that budget. Neither score transfer rule improved on plain BM25 at the primary endpoint.

These are retrieval results from full-history indexes. No reader ran. They cannot establish answer accuracy, successful chronological compaction or recovery from a persistent 1,000-token store.

## What ran

The [cleaned S release](https://huggingface.co/datasets/xiaowu0162/longmemeval-cleaned/blob/main/longmemeval_s_cleaned.json) has 500 histories, one per question. A hash-ordered 12-item pilot preceded 488 test items. The [official protocol](https://github.com/xiaowu0162/LongMemEval#data-format) identifies 30 abstentions without ordinary positive retrieval targets. Their exclusion at scoring left 11 pilot and **459 held-out** questions. The 20-case semantic sample and its source premises were fixed before pilot retrieval. The reviewer knew this sample. Method selection received no held-out retrieval scores. The pilot was run with four controls, then repeated with the two additional fixed methods. There was no coefficient fitting.

The [frozen protocol](PROTOCOL.md) describes the exact prefix and tie rules. Each ranker receives a single question after indexing the history. Prior prepends the immediately preceding user prompt to a selected assistant message. Window ranks all adjacent pairs as BM25 documents. Spread adds 0.65 times the larger adjacent score to each original BM25 score. Forward adds 0.65 times the preceding score. All use original scores once and stay within the session. Recent traverses stored order in reverse. Dates, roles, separators and final LF are charged every time. Strict prefixes stop at the first overflow, even if the result is empty.

Session All requires at least one returned record from every target session. Partial averages the fraction of those sessions represented per question. Marked All requires every release-marked utterance in full, including all its pieces under chunking. These measures can disagree with each other and with the text's meaning.

## The 256-token test

The primary analysis uses whole messages. The [pilot](TABLES.md#pilot-11-eligible-questions) gave 6/11 session All for both BM25 and Prior, 5/11 for Spread and 4/11 for Forward and Window. Held-out results below use the same strict prefix. Rates are percentages. The last column is complete semantic support on the 19-case diagnostic.

| Whole-message method | Session All | Partial | Marked All | Empty | Mean tokens | Supported |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| BM25 | 40.96 | 54.72 | 30.28 | 20.48 | 127.1 | 10/19 |
| Prior | 51.42 | 67.38 | 31.59 | 1.96 | 148.4 | 9/19 |
| Window | 23.53 | 45.15 | 14.60 | 18.52 | 80.0 | 6/19 |
| Recent | 0.65 | 0.76 | 0.00 | 63.18 | 73.0 | 0/19 |
| Spread | 30.94 | 49.36 | 22.88 | 22.22 | 101.6 | 8/19 |
| Forward | 16.12 | 25.56 | 9.59 | 56.64 | 62.6 | 2/19 |

Prior beat BM25 on Session All for 49 questions and lost on one. The paired difference was **+10.46 percentage points** with a 95% interval of +7.63 to +13.51. Its Marked All difference was +1.31 points, with an interval of −0.65 to +3.27. Spread lost 10.02 points on Session All (−13.07 to −7.19), and Forward lost 24.84 (−28.98 to −20.92). Intervals are descriptive paired percentile bootstraps of 2,000 question samples with seed 17. Reused sessions can induce dependence and there is no correction for multiple comparisons. See [paired outcomes](runs/test/paired.csv).

**A short prompt can earn a session hit without preserving the requested response.** In a [post-hoc breakdown](runs/test/prefix_changes.csv), 30 of Prior's 49 newly complete session sets came from empty BM25 prefixes. None of those 30 had all marked messages. Among 53 single-session assistant questions, Prior raised Session All from 50.9% to 90.6% while Marked All fell from 35.8% to 22.6%. By contrast, in 121 multi-session questions Prior raised Session All from 16.5% to 24.0% and Marked All from 9.1% to 12.4%. With 294 questions requiring multiple sessions, Window never covered every session at 256 tokens. The [strata table](runs/test/strata.csv) distinguishes the question category from the number of target sessions.

## Budget and record size change the conclusion

The sensitivity policy splits long messages losslessly into pieces with at most 96 body tokens and repeats the header. The percentages in each cell are **Session All / Marked All**. Fixed-k entries charge the resulting serialized length without imposing a token cap.

| Method | 5 records | 256 tokens | 1,000 tokens |
| --- | ---: | ---: | ---: |
| Whole BM25 | 73.0 / 55.1 | 41.0 / 30.3 | 69.5 / 54.7 |
| Whole Prior | 70.4 / 55.8 | 51.4 / 31.6 | 71.0 / 58.4 |
| Whole Spread | 66.4 / 50.5 | 30.9 / 22.9 | 58.6 / 45.5 |
| Chunk BM25 | 71.0 / 42.0 | 56.0 / 27.2 | 81.9 / 54.2 |
| Chunk Prior | 69.1 / 41.8 | 55.1 / 27.9 | 81.0 / 58.0 |
| Chunk Spread | 63.2 / 37.9 | 40.7 / 20.0 | 75.6 / 52.9 |

Chunking plain BM25 increased 256-token Session All by 15.03 points against whole BM25, but Marked All fell 3.05 points. Empty prefixes disappeared. In single-session assistant questions, chunk BM25 found all 53 sessions but only 7 complete marked messages. Requiring all pieces is a deliberately strict criterion. A short excerpt may still contain the required fact. Only whole messages at 256 received a semantic review.

At 1,000 tokens, whole Prior improved Marked All over BM25 by **3.70 points** (1.74 to 5.66) with 20 gains and three losses. Mean payload rose from 791.8 to 799.3 tokens. At five whole messages, plain BM25 covered more complete session sets, with 1,127.4 mean tokens versus 906.9 for Prior. These two metrics capture different constraints. The [full tables](TABLES.md) cover 1, 3, 5, 10 and 20 records and 128, 256, 512 and 1,000 tokens for every method, with supplementary [cross-policy estimates](runs/test/secondary_pairs.csv).

## Age and source quality

For targets with 0–9, 10–24 and 25+ later listed sessions, whole BM25 at 256 recovered 51.3%, 46.9% and 47.7%. Prior recovered 63.8%, 57.4% and 57.9%. There were 224, 258 and 390 target sessions respectively. For the 303 questions whose oldest target had 25+ later sessions, whole BM25, Prior and Spread achieved Session All of 36.6%, 44.9% and 25.1%. This descriptive gradient also reflects the number of required sessions. See [target-level recovery](runs/test/age.csv).

The [source check](logs/schema.out) found 211 of 500 histories out of timestamp order, 95 with repeated timestamps and 76 with at least one history timestamp after the question clock. In 44 histories at least one target timestamp was later than that clock. Among the 459 scored test queries, 39 had this anomaly. Restricting to the other 420 gave Session All of 42.6% for BM25 and 53.6% for Prior at 256. There were 13 histories with repeated session IDs and none with repeated target IDs. In 32 non-abstention histories, including 29 scored test histories, at least one target session lacked a marked turn. The two automatic metrics are reported separately. No anomaly was removed from the main calculation.

## Semantic audit

One AI reviewer authored [source premises](offline/facts.txt) for 20 hash-selected test cases before retrieval. One question had an unsupported timing assumption about bicycle service, leaving 19 scored cases. For each case, identical returned texts were merged across methods. The reviewer assessed 65 distinct packets without method labels, then expanded them to 114 case-method outcomes. No explicit conflicts were recorded. A case required a complete uncontested premise route. The sample is too small and the authorship too intertwined to resolve a one-case gap. See [source notes](SOURCES.md), [labels](audit/labels.txt) and [outcomes](audit/results.csv).

For Prior, four full session hits lacked sufficient text. In case 155 the requested study description was absent even though the user's request for studies was present. In case 413 a coastal trip and use of a lens were visible but the lens type was missing. In case 483 the reverse happened. A single message supplied the relevant personal details, while the released evidence locations spanned two sessions. Judging recovery by locations alone would miss this alternative.

## Cost and validation

All six methods and both policies ran on one Intel Core i7-7500U logical CPU under a 960 MiB address-space limit. The [held-out run](logs/test_all.time) took 608.44 seconds wall time and 152,148 KiB peak RSS. [Scoring](logs/scoretest.time) took 9.14 seconds. The initial and frozen pilot retrievals took 16.43 and 23.98 seconds. The run had zero GPU, model-generation or automated semantic-verification calls. The AI review is additional unpriced effort. There is no GPU timing, dollar-cost estimate or end-to-end QA latency.

The average whole-message history contained 493.5 records and 505,710 serialized UTF-8 bytes. BM25 and Prior cost 35.20 and 35.38 ms respectively to index, 1.92 and 1.85 ms to rank, then 34.49 and 29.95 ms for all nine prefix diagnostics. Their rank p95 values were 2.97 and 3.21 ms. Chunking raised preparation from 0.85 to 642.76 ms per history and average serialized size to 535,589 bytes. The [cost table](runs/test/costs.csv) separates source loading, preparation, index build, ranking and repeated serialization. Times share setup across controls. Tokenizer passes measure the experiment's entire grid. A single-budget service might use fewer passes.

[Seven unit tests](logs/tests_final.out) passed. [Post-run validation](logs/verify.out) checked all 976 held-out case-policy rows, all 52,704 budget points and 49,572 eligible scores. For four fixed histories in each split it re-encoded every saved budget prefix and checked 192 next-record overflows per split. No failed retrieval rows or cap violations were found. The empty prefixes in the tables are measured retrieval failures under the strict rule. [Commands and replay instructions](README.md) describe how to inspect the evidence.
