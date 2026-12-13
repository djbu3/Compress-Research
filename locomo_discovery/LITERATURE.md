# Retrieval under an evidence budget

The literature map contains **24 detailed studies**. Each entry gives its publication or preprint year, source, method, author-reported result, evaluation, limitations, implementation status and available compute information. Follow the linked files for the full entries. Where hardware, runtime or an exact paper snapshot could not be verified the entry says so. The search covers recent work through 13 December 2026. It is a targeted review with incomplete indexing, including very recent preprints. None of the author scores are treated as our own measurements.

| Evidence file | Detailed entries | Search record |
|---|---|---|
| [Agent memory](papers/agents.md) | MemRx, D-ACR, ContextFact, FlexA-Mem, Raw-RAG, MemCompile, MemFit, Entity–Memory Graph Retrieval, training-free fusion and MemGAS | [ArXiv, OpenReview, proceedings, GitHub, Semantic Scholar attempts](papers/agents_search.md) |
| [Retrieval and compression](papers/retrieval.md) | Context is Gold, SCAR, structured dialogue refinement, Provence, SpectRAG, Recall Is Not Enough, LMVU and HAKARI-Bench | [Queries and document inspections](papers/retrieval_search.md) |
| [Evaluation and optimization](papers/evaluation.md) | LoCoMo, LongMemEval, SCALE-QA, MemGov, MiniCheck and Learning to Branch | [ACL Anthology, NeurIPS, OpenReview and code checks](papers/evaluation_search.md) |

## What a fair competitor should do

Score the evidence delivered by the memory through the same channel. Identical initial text, model allowance, token counting, answer-free evaluation and disclosure of omitted features matter more here than a paper's generated-answer leaderboard position. Our five priority comparisons are the [ContextFact window diagnostic](https://arxiv.org/html/2611.29155v1#A5.SS2), [D-ACR](https://arxiv.org/abs/2612.01976), [MemFit local retrieval](https://arxiv.org/pdf/2610.00872#page=5), [Raw-RAG](https://arxiv.org/html/2610.30755v1#A1.SS1) and [lexical–dense fusion](https://arxiv.org/abs/2606.04194). We tested these as components, including the released span selector and fusion function. We also tested a one-hop adaptation of [SCAR](https://arxiv.org/abs/2606.16661v2) after the first comparison. See [exact adaptations and omissions](BASELINES.md). We cannot infer that complete competing systems would rank in this order. In particular a trained router, captions, stored provenance, extra queries and large model synthesis add information or compute. We did not reproduce the trained [MemRx router](https://arxiv.org/abs/2612.10320) or full generative pipelines.

## Gaps grounded in the observations

1. **What counts as a recovered answer premise?** [LongMemEval](https://arxiv.org/abs/2410.10813) distinguishes stages of use. [Bala](https://arxiv.org/abs/2607.00725v2) motivates checking the actual packed evidence. Here the LongMemEval session and marked-message measures can move in opposite directions. A scientific comparison needs independent sufficient-fact sets, accepted alternatives and separate errors for contradiction, missing storage and missed retrieval. The LoCoMo annotations are still imperfect.
2. **When is an extra turn worth its tokens?** [ContextFact](https://arxiv.org/html/2611.29155v1#A5.T8) tests overlapping two-turn windows. [SCAR](https://arxiv.org/pdf/2606.16661) already selects neighbors conditionally. [D-ACR](https://arxiv.org/abs/2612.01976) optimizes contiguous spans. A strict fixed token cap, all-facts outcome and an intervention holding the candidate order constant distinguish ranking effects from allocation effects. On these histories the first two are easy to confound.
3. **Admission versus survival.** [MemCompile](https://arxiv.org/abs/2610.23313) and [FlexA-Mem](https://arxiv.org/abs/2610.33274) expose multiple views of earlier work. We charge every persistent view and disallow fetching retired text. Under that constraint unusually high adjacent retention can coincide with almost no acquisition. The right comparison tracks each question from the first point at which a sufficient set is available.
4. **Where should optimization begin?** [PACMS](https://arxiv.org/abs/2606.20047) already gives a budgeted selection framework, and [LMVU](https://arxiv.org/abs/2610.29234v1) learns marginal utility. The archived selector frequently has no credible alternative on which to act. See [pool audit](research/POOLS.md). A future training set should include difficult alternative pools and validated marginal gains.

## Second novelty check after seeing the results

A focused second pass searched the following strings in addition to the three search logs. Some searches returned unrelated or sparse results. Access to direct Semantic Scholar lookups was incomplete. A missing match carries little weight.

- site:arxiv.org conversational memory retrieval 'adjacent' pair reranker question-reply marginal gain center neighbor expansion evidence cost
- site:aclanthology.org evidence multi hop marginal score cross encoder adjacent sentence difference conditional incremental retrieval
- site:openreview.net LoCoMo memory information density compact evidence graph forgetting cost retrieval compression update
- site:semanticscholar.org retrieval conversation evidence compression memory LoCoMo late interaction context window
- site:github.com LoCoMo conversational memory retrieval compact 'pair' cross encoder rerank temporal

| Candidate claim | Closest inspected precedent | Defensible difference and risk |
|---|---|---|
| Score the pair, then decide how to spend the budget on its members | [ContextFact](https://arxiv.org/abs/2611.29155), [SCAR](https://arxiv.org/abs/2606.16661v2), [D-ACR](https://arxiv.org/abs/2612.01976) | The exact clipped difference from an anchor logit is a local heuristic. The matched comparison cannot establish a reliable advantage over ranking pairs. No priority claim. |
| A cheap pair index can substitute for denser retrieval on short dialogue | [MemFit](https://arxiv.org/abs/2610.00872), [training-free fusion](https://arxiv.org/abs/2606.04194), [Raw-RAG](https://arxiv.org/abs/2610.30755) | The interesting part is the measured storage, latency and transfer boundary. BM25, overlapping windows and cross-encoding are established. |
| Preserve report times with short, local event writes | [Multi-Granular Tree Memory](https://arxiv.org/abs/2612.14626), [ContextFact](https://arxiv.org/abs/2611.29155), [MemCompile](https://arxiv.org/abs/2610.23313) | The isolation of reporting dates is an engineering control. Session summaries and temporal locality have clear precedent. The dated writer still hallucinates. |
| Distinguish new facts from stable history under capped admissions | [MemStrata](https://arxiv.org/abs/2610.05343), [SCALE-QA](https://aclanthology.org/2026.emnlp-main.1550/), [PACMS](https://arxiv.org/abs/2606.20047) | A matched active-state-only trajectory with first-availability denominators is useful. Density and diminishing returns are standard ideas. |
| Predict the benefit of verification or a solver before paying for it | [MiniCheck](https://aclanthology.org/2024.emnlp-main.499/), [LMVU](https://arxiv.org/abs/2610.29234v1), [PROBE](https://aclanthology.org/2026.emnlp-main.1379/) | Cached choice scarcity supplies a negative control, without having trained or validated a savings predictor. Related distillation already exists. |

The narrower empirical claim is that a gap from compressed to raw retrieval can reverse with the ranker, while a useful neighbor policy can change sign with the available room for evidence from elsewhere. [Han](https://arxiv.org/abs/2611.08341) also studies compressed agent embeddings and structure. We avoid claiming novelty for low-bit indexing. [The evidence and remaining blockers](FINDING.md) set the limits on any publication claim.
