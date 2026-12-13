# Which comparisons ran on LoCoMo

**The strongest raw development control reached 71.94% with a fixed pair reranker.** Selective lift reached 73.16%, a gain of 1.22 percentage points. That falls below the [two-point development rule](PROTOCOL.md). The comparison against only 32 fixed pairs would have suggested a 6.01-point gain. The [freeze](LOCK.md) retained both controls and treated lift and max as a family.

## What counts as success

Each positive question needs all premises of at least one sufficient route in the delivered text with no explicit conflict for those premises. The [scorer](src/judge.py) uses offline support spans. The writer sees no questions or historical reference ledger. The ranker sees the original question and the deployed records. There is no answer generation in this study. Published answer scores, session hits and gold-turn recall measure different outcomes. See the [paper review](papers/agents.md), [retrieval studies](papers/retrieval.md) and [evaluation review](papers/evaluation.md).

Development percentages are the arithmetic mean of two **history-level** rates over 19 sessions each in conv-26 and conv-30, evaluated at the endpoint. For example, lift recovered 100/137 and 55/75 at 256, or 73.16% macro and 73.11% pooled. The [per-history table](tables/main_dev/scores.csv) distinguishes these. The seven exposed comparison histories are separate. These development maxima are exploratory.

The unit delivered is one decoded record. [Long lines](src/memory.py) over 96 Qwen tokens are split into pieces targeting at most 64. A record can therefore be part of an utterance. Rank prefixes stop before exceeding 256 tokens, charging the visible date, speaker when present and newline. No skipping or partial last record. @5 counts records. Windows expand in rank order, preserve order within a window and deduplicate by position. The last window can lose a member. Adjacent means consecutive records with the same visible report date. A date group can differ from a source session. The prefix cost sums separately tokenized records. Storage uses a single tokenization of the complete serialization.

## Published components and local changes

The table reports **local macro percentages at 256** on uncapped text-only raw histories. Only two upstream functions ran directly through [the comparison harness](src/compare.py). I checked the cached Python files against the Git blobs for DyCP, agent-memory-bench and ContextFact. The other comparisons implement specific components locally. None reproduces an entire paper's experiment.

| Method and release | What ran | Development result |
|---|---|---|
| [D-ACR](https://arxiv.org/abs/2612.01976) · [DyCP ace286c](https://github.com/emorynlp/DyCP/blob/ace286c0affbc201b7f5ec052e66fb59f74cc544/dycp.py#L6-L30) | Official `KadaneDial` on nonoverlapping same-date two-record blocks joined by `[SEP]`. MiniLM or E5 replaces Contriever. Subtract 0.6 after standardization, require gain 1.0 even for the first span, sort selected spans chronologically. Singleton or near-constant inputs use the first block. The short prefix can discard later relevant spans. | MiniLM 11.11, E5 11.78 |
| [Weighted RRF, agent-memory-bench 6cedf16](https://github.com/thomasfevre/agent-memory-bench/blob/6cedf162c6e145ae5be8e6dcd642c6a9f2a26e64/src/locomo_hybrid_fusion.py) | Official `weighted_rrf`, equal lexical and dense weights, reciprocal rank offset 60. Both lists include all single records. Upstream defaults use windows, depth 20 and a 500-word budget. No weight fitting here. | MiniLM 52.99, E5 57.42 |
| [Late interaction plus BM25](https://arxiv.org/abs/2606.04194) · [opsem 68186a4](https://github.com/Chrislysen/opsem/blob/68186a45882dd85ea66fcc70ee38ba28f6de9a90/tune13_interaction.py#L239-L260) | [Local session scoring](src/matched.py) sums standardized maximum MiniLM cosine and whole-date BM25 equally. Upstream fits weights on other histories. Deliver a ranked date's records chronologically. The local inner variant orders within the date by single-record hybrid score. | Chronological 25.19, inner 54.82 |
| [Raw-RAG](https://arxiv.org/html/2610.30755v1#A1.SS1) · [9563919](https://github.com/Litmeb/RAW-RAG/tree/95639191e9547219b426710e50fe1a36235e26fc) | [256-token chunks](src/chunks.py), overlap 32. Rank up to 128 by MiniLM, optionally rerank using the local cross-encoder, expand the first 15 to all intersecting records. The two histories had only 79 and 63 chunks. No image captions, external API or answer reader. | Dense 27.01, reranked 63.32 |
| [MemFit](https://arxiv.org/pdf/2610.00872#page=5) · [a0ea011](https://github.com/mitchellpiehl/MemFit/tree/a0ea0112615aa5cd9364d7a7afec0bee10825977) | [Local fusion](src/policies.py) takes the union of the top 60 per list. Min-max normalize within that union, weight dense 0.70 and lexical 0.30. Add 0.10 for parsed speaker match, 0.05 year and 0.08 month. Score centers alone or append previous and next. No segment summaries, feedback query, temporal rewriting or MemFit reranker. | Centers MiniLM 55.85, E5 62.77. Both neighbors 52.99, 60.04 |
| [ContextFact Table 8](https://arxiv.org/html/2611.29155v1#A5.T8) · [cbdc5c1](https://github.com/JiayuHuang01/ContextFact/tree/cbdc5c1e445ad7e7b25be18f9869c2d45bf94dcb) | [Window diagnostic](src/spans.py) compares single records with overlapping pairs at stride one. No entity reconstruction, fact bank or multi-view retrieval. Width four at stride two is an additional [granularity control](https://github.com/thomasfevre/agent-memory-bench/blob/6cedf162c6e145ae5be8e6dcd642c6a9f2a26e64/src/locomo_granularity.py). | E5 single 55.61, pair 58.90, four 53.25. MiniLM 44.26, 40.80, 43.71 |

Sources for these numbers are [main development](tables/main_dev/summary.csv), [matched controls](tables/match_ext_dev/summary.csv) and [chunk results](tables/rag_dev/summary.csv). The [chunk log](logs/chunks_dev.log) gives the actual candidate counts.

## Simple controls and matched compute

BM25 uses lowercase ASCII words, distinct query terms, k1 1.5 and b 0.75. Dense retrieval uses 384-dimensional mean-pooled normalized vectors saved as FP16. The hybrid sums standardized BM25 and cosine. Spread adds 0.65 times the larger neighboring score, using zero on an absent side. Quantization controls use 8 or 4 bits with a scale per vector, or a single sign bit per dimension. [Model revisions](model_download.sh) and the [MiniLM revision](mini_download.sh) pin E5-small-v2, all-MiniLM-L6-v2, the MS MARCO MiniLM-L6 cross-encoder and the secondary BGE reranker. The development cross-encoder below is MS MARCO.

| Raw retrieval rule | @5 | 256 | Mean cross-encoder scores per query |
|---|---:|---:|---:|
| BM25 | 47.41 | 47.41 | 0 |
| BM25 spread | 57.85 | 57.48 | 0 |
| E5 hybrid spread | 65.39 | 65.02 | 0 |
| E5 hybrid plus best incident pair, equal standardized weights | 65.26 | 65.63 | 0 |
| Hybrid singles / dense pairs, top 32 | 64.29 / 67.45 | 64.96 / 67.15 | 32 |
| Hybrid singles / dense pairs, top 96 | 71.34 / 71.88 | 70.97 / 71.94 | 96 |
| BM25 pairs, top 32 | 68.97 | 68.61 | 32 |
| Hybrid lift, 10 anchors | 69.27 | 69.27 | 27.88 |
| Hybrid max / lift, 32 anchors | 70.73 / 73.83 | 71.70 / 73.16 | 88.52 |

The [matched run](src/extend.py) reranks MiniLM hybrid singles or dense pairs. Lift and max score the top hybrid anchors and each distinct incident pair. Max uses the pair score to promote a neighbor. Lift subtracts 1.5 from the pair score and applies an additional penalty of up to 4 when the anchor outscores the pair. Both retain the larger available score. Pair lengths differ from single lengths, so matching upper bounds on evaluations does not equalize compute. Directed discounts and score transfer reached 67.88 and 67.58. Random orders with seeds 17, 29 and 43 reached 1.33, 0.36 and 2.06. Shared offline logits reduce repeated experiment work. [Batch timing](logs/extend_dev.log) cannot estimate single-query latency.

## Stored memories and the three-session pilot

The [archive loader](src/memory.py) checks each earlier state’s digest and record sequence. F permits overflow to prioritize preservation. B caps the complete serialized text at 1,000 tokens. Vector bytes are additional. B1 edits the list in F and rewrites in B. B2 adds one revision. Later capped B1 uses separate history and current lists, B1s shortens those lists and B1p uses two paragraphs. The pilot used the earlier rewrite prompt and the successful structured-output repeat. The initial malformed audit run contributes no scores.

JG and JS propose atoms and merges in one call. JG uses greedy coverage per token, JS uses linear relaxation and integer selection. C2 adds at most one generation call for up to two disjoint groups ranked by summed dual prices. S2 uses similarity and D2 the anchor price. Joint methods screen candidates and check at most 24 in two batches. Uncovered turns can enter F through verbatim fallback. The [saved pool analysis](research/POOLS.md) found no gain in coverage or token cost from exact solving on 355 fixed final matrices. In nine paired updates C2 missed 45 of 243 operational targets against 43 for JS while spending 5,980 extra generation and audit tokens. An operational target is a generated atom or retained line and can differ from a reference fact.

[Main](tables/main_pilot/summary.csv) and [additional](tables/extra_pilot/summary.csv) pilot rows use the first three sessions of conv-41. Each cell reports **stored complete / BM25 complete at 256**, both out of 11 eligible positives. This differs from the earlier independent 103-fact audit and nine-question answer test.

| Sequential method | F | B |
|---|---:|---:|
| B1 | 7 / 6 | 2 / 2 |
| B2 | 7 / 6 | 2 / 2 |
| JS | 6 / 4 | 5 / 5 |
| C2 | 3 / 3 | 5 / 4 |

The separate capped replays use JS parents. JG, S2 and D2 each returned 5 / 5, C2 returned 4 / 4. They are one-step comparisons. Exhaustive model checking, flat signatures, structured signatures and bounded checking returned 2, 3, 6 and 5 complete cases at 256 respectively. Full raw text retained 10 and returned 7 by BM25 or 9 by lift. The revised [session-only writers](src/writer.py) yielded 7 / 5 for grouped events and 10 / 6 for atoms. [Complete text sizes](tables/codec_pilot.csv) were 514 and 1,109 tokens respectively, versus 1,919 for raw with factored dates. The separate speaker-switch encoding used 1,805.

## Development storage tradeoff

The two new writers use one independent Qwen3-4B-Instruct-2507-FP8 call per session per arm, temperature zero, seed 17 and 640 output tokens, without a semantic audit. The [revised runs](logs/writer_dev.log) include the repeated pilot. Events group related details while atoms split compound statements. The [admission controls](src/store.py) operate on retained text plus the current batch. They compare newest first, oldest first, stable hash, term rarity, detail, detail per token and diminishing returns for repeated terms. They charge date headers and recheck final serialization.

| Development memory | Full | 256 with MiniLM hybrid | Best observed 256 and ranker |
|---|---:|---:|---|
| B1 F | 64.58 | 44.80 | 50.69 lift |
| JG F | 68.97 | 43.04 | 54.77 max or lift |
| JS F | 69.27 | 44.37 | 49.66 E5 spread |
| Atoms, uncapped | 76.08 | 46.52 | 60.66 E5 pairs |
| Events, uncapped | 61.51 | 45.48 | 51.37 reranked both neighbors or lift |
| Events, density at 1,000 | 26.77 | 24.04 | 24.77 MiniLM or binary MiniLM |
| Events, diverse at 1,500 | 35.15 | 31.33 | 32.06 E5 hybrid |
| Events, diverse at 3,000 | 54.04 | 41.23 | 44.75 E5 |
| Raw, diverse at 6,000 | 74.67 | 48.20 | 53.85 E5 |

The [capped sweep](tables/caps_dev/summary.csv) shows event FIFO at 12.57 and detail at 22.95 under MiniLM hybrid at 1,000. Density’s 1.09-point lead over detail is below the development margin. The [older controls](tables/main_dev/summary.csv) gave B1 14.20, B1s 8.74, B1p 7.16, JG 7.71 and JS 10.38 under the same ranker and cap. The common column is the fairer comparison because rerankers ran only on selected arms. All events fit at 6,000 in development. The diverse policy at that budget was an extrapolation for longer histories.
