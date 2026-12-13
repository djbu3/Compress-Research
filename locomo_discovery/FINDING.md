# Where a second turn earns its place

**The most useful outcome is a simple retrieval recipe and a conditional finding about its failure.** We have evidence for an engineering improvement and a better diagnostic. A novel general consolidation algorithm and a publication-level generalization claim remain unestablished.

## What I would deploy

For LoCoMo-like conversations with many short exchanges, keep a reversible archive of the normalized turns. Factor the report date and alternating speakers. Rebuild an index of overlapping adjacent pairs within each date. Query it once with BM25, score the top 32 pairs with ms-marco-MiniLM-L6-v2, and unpack them in descending score order. Keep the first appearance of each turn. Stop before the next whole turn would overflow the context. This needs no model at write time, no online semantic checks and no persistent vectors. [Runnable implementation](src/serve.py) · [Measurements](RESULTS.md).

On seven exposed histories, complete evidence at 256 rose from 32.42% with MiniLM singleton retrieval to **63.08%**, with improvement on all seven histories. The paired difference was +30.66 percentage points, history bootstrap interval +26.60 to +35.09. Full preservation remained 99.54% and @5 reached 60.89%. The actual 256-token payload averaged 233 tokens. The method still failed on 364 of 1,001 eligible questions. In 360, a sufficient set was stored. Three were missing and one conflicted. Raw full preservation below 100% reflects the reference and judgment process, despite exact source-text reconstruction.

The more elaborate selective ranker reached 64.08%. It gave a neighbor the joint logit minus 1.5, subtracting up to four more points if the pair weakened its anchor. Against lexical pair ranking the gain was +1.01 points [−1.17, +2.74]. Against 96 dense pairs it was +0.59 [−0.44, +1.87]. Its approximately 89 CE inputs and 6,817 CE tokens per query in the warm test exceed the simpler method's 32 and 2,976. Full-history paired comparisons and the independent audit do not justify the extra complexity. For a CPU-only fallback, pair BM25 alone reached 52.44% at 0.16 ms median on the Spark host.

## Mechanism

The original raw index retrieved one utterance at a time. A listener's question may name the relevant event while the following reply supplies the fact. A pair supplies both cues to the scorer. Returning both also spends twice on nearby text when the actual evidence is distributed. Three comparisons separate these effects.

1. **Proposal and scoring.** Changing only BM25's unit from singleton to pair raised complete retrieval at 256 from 41.84% to 52.44%. Reranking the lexical pairs added 10.63 points [7.94, 13.14]. With 32 reranked lexical candidates in each arm, pairs beat singletons by 10.43 [6.28, 13.67]. Pairs are longer, so equal candidate counts still have different costs.
2. **Emitting evidence.** Hold the reranked pairs fixed. Returning both delivered 63.08%, retaining only the first 55.69%, only the second 49.44%, and the higher BM25 member 50.15%. Among 139 questions with a documented adjacent two-turn solution and no singleton solution, both versus higher BM25 was 77.70% versus 31.65%. For 143 questions requiring several report dates, both and higher BM25 each reached only 8.39%. The latter indicates a serious cross-session retrieval problem. These are descriptive strata derived after scoring, never routing inputs.
3. **Transfer.** On [LongMemEval-S](generalization/CE.md) the analogous units are chunks up to 96 body tokens. At 256, 459 questions were eligible. Pairs reached 35.73% complete target sessions and 17.86% complete marked messages. Keeping the stronger member reached 56.43% and 29.41%. Among 294 multi-session cases complete sessions rose from 5.10% to 35.71%. At 1,000, both instead led on marked messages 62.31% to 51.85%. Unconditional singleton CE32 reached 57.52% and 31.81% at 256. Use it as the safer reference for longer chunks. Session IDs and marked messages are proxy outcomes. The 19-case premise check found sufficient evidence in 12 singleton CE32 sets and nine pair sets. There is no direct equivalence to LoCoMo's semantic percentages.

The last intervention limited the cost of a single pair to half the context before deduplication, falling back to the stronger endpoint otherwise. At 256 it recovered 62.81% on LoCoMo and 28.76% marked messages on LongMemEval. At 128 it cost 5.51 LoCoMo points versus both. Above 256 it made no difference here. This rule was invented after seeing both datasets. It motivates measuring opportunity cost but cannot serve as independent validation. [LoCoMo](tables/half/summary.csv) · [LongMemEval](generalization/ENDPOINTS.md).

## How much to store

| Operating point | Full | Complete at 256 | Mean text tokens | Full points per 1,000 text tokens | Mean maintenance model tokens per update |
|---|---:|---:|---:|---:|---:|
| Reversible speaker and date format, lexical pair 32 | 99.54 | 63.08 | 17,907 | 5.56 | 0 |
| Independent atomic writer, dense pair 96 | 80.14 | 60.28 | 10,495 | 7.64 | 1,212 |
| Independent event writer, dense pair 96 | 64.98 | 51.76 | 5,711 | 11.38 | 1,106 |
| Event density, 1,000 cap, MiniLM plus BM25 | 14.99 | 14.03 | 998 | 15.02 | 1,106 |

These ratios use macro preservation divided by average text length. They reward tiny stores with poor absolute coverage. Apply a minimum absolute requirement first. The reversible archive uses 26,882 compressed bytes and no persisted keys. Atomic pair96 needs 696,741 bytes with FP16 keys, and event pair96 needs 299,914. With lexical pair32 the UTF-8 atomic and event bodies alone cost 51,511 and 28,042 bytes and retrieve 54.59% and 47.28% respectively. Compare like codecs. DEFLATE on the event body alone reduces it to 9,620 bytes. Compression of bytes is separate from token compression. Warm median latency for the standalone archive was 10.07 ms. [Detailed accounting](tables/report/live.csv) · [Frontiers](FRONTIER.html).

For a hard text limit use independent event lines, density admission at 1,000 and the tested coverage policy for larger budgets. At 1,000, the event policy preserved 14.99%, compared with 9.88% for the archived digest, a paired +5.11 points [0.83, 8.28]. Their actual average text lengths differ. The digest used only 813 tokens. At 1,500, 3,000 and 6,000 the chosen event policies preserved 20.61%, 37.57% and 64.24%. At 6,000 most complete event streams already fit. E5 is a strong secondary search choice. A hard 1,000-token store cannot be recommended as a reliable factual record here.

## Which part failed?

* On the 1,000-token density trajectory, 680 questions never had complete support in a committed state, 170 lost it by the end and 151 retained or regained it. At 256, only ten additional questions with stored support failed search. For raw dialogue this balance reversed. Improve acquisition and representation under a tight cap. Improve retrieval for the reversible archive.
* Holding old records first gave 100% adjacent survival but 164 unchanged updates out of 202. Density accepted enough evidence on first availability for 303 questions, compared with 122 for old-first and 566 for FIFO. FIFO lost 474 previously supported questions. Of the 680 never supported, 348 were never supported even in the uncapped event stream. The other 332 were supported in the uncapped trajectory and never in the capped one. This isolates additional admission loss within the fixed candidate stream.
* One atomic record dated a tournament in 2024 inside a 2022 report. An event record put a pet purchase two days before a June report despite evidence of earlier ownership. Attaching dates externally did not eliminate temporal hallucinations. See [blindly identified cases](CASES.md) and [exact evidence](tables/report/evidence.jsonl.gz).
* On the original same-pool comparison exact selection saved zero tokens and gained zero rows over greedy in 355 valid updates. Few accepted alternatives survived local dominance checks. [Pool analysis](research/POOLS.md). This is evidence about these pools. Different candidate generation or different prices might matter elsewhere.

## Decision on research value

[ContextFact](https://arxiv.org/abs/2611.29155), [SCAR](https://arxiv.org/abs/2606.16661), [D-ACR](https://arxiv.org/abs/2612.01976) and [Raw-RAG](https://arxiv.org/abs/2610.30755) provide close precedents. The strongest contribution here is an empirical explanation supported by a controlled intervention, an evaluation that tracks complete evidence, and a useful negative result on solver effort. A universal advantage, a new optimum or a top-tier paper is unsupported.

The highest-value next experiment freezes paired versus singleton emission before receiving new histories. Cross dialogue style with independently controlled chunk length and evidence dispersion. Use fresh human-annotated sufficient routes with double reading of contradictions and misses. Only then test a learned choice between including a companion and reaching another session. [Scaling and power assumptions](SCALE-PLAN.md). The current repeated/exposed histories, seven units, one generator family, modest encoders, incomplete reproduction of proprietary pipelines, possible witness omissions and reliance on AI reviewers all limit inference.
