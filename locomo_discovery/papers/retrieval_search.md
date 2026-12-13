# Search record for retrieval, compression and evidence selection

**Review date** 13 December 2026, Korea Standard Time. [Main evidence review](retrieval.md) records the eight profiles and supplementary targeted checks. The web tool received 20 batches containing 62 search strings. Each used long-result mode. The strings below are the actual inputs in batch order, including searches that returned no useful records. Results may change as indexes update.

## Scope and limits

I prioritized 2025–2026 results with implementable retrieval or selection controls, numerical comparisons and a primary paper. I included older direct precedents and looked beyond agent benchmarks for neighboring-context selection, evidence sets, graph reranking, cost-aware coverage and quantization. The novelty check included conversational memory and LoCoMo specifically. Web discovery targeted arXiv, ACL Anthology, OpenReview, Semantic Scholar, GitHub and general search. Domain filters were discovery aids. Some results were unofficial mirrors, rewritten abstracts or unrelated works. I used primary papers, author repositories and original technical notes for the cited claims. Discovery was selective and did not constitute a systematic review or priority search.

I checked the PDF tables and methods for all eight detailed profiles. Table numbers, sections or page links are in the review. For [AdaGReS](https://arxiv.org/abs/2512.25052) the direct PDF failed to open through the browser and I used the authors' abstract only. [Bala v2](https://arxiv.org/abs/2607.00725v2) appears under a different title in some search results. [CARROT](https://arxiv.org/abs/2411.00744) was previously indexed as CORAG. Missing public code in a targeted search is inconclusive. Benchmark results, compute and timings in this review are author reports. I made no external submissions, downloaded no repositories and ran no models or benchmarks.

## Exact query strings

### 01 · Web search

- `site:arxiv.org 2025 2026 RAG passage selection cost-aware rerank marginal relevance token budget utility diversity pack`
- `site:aclanthology.org 2025 2026 retrieval set reranking marginal utility diversity RAG token cost context selection`
- `site:openreview.net 2026 RAG context selection marginal utility retrieval budget redundancy relevance reranker passages`

### 02 · Web search

- `"token" "utility" "redundancy" greedy budget diverse retrieval RAG reranking 2026 arxiv AdaGReS`
- `site:arxiv.org 2026 RAG knapsack submodular cost diversity packing context length marginal gain`
- `site:semanticscholar.org 2026 RAG marginal utility contextual retrieval diversity token budget`

### 03 · Web search

- `site:arxiv.org passage rerank retrieved neighboring adjacent chunks ranking QA pair conversational retrieval context 2025 2026`
- `site:aclanthology.org question answer pair historical dialogue turn ranking context response retrieval adjacent chunk 2025`
- `site:arxiv.org neighbor retrieval chunk contextual embedding rerank token cost 2026 rag adjacent document window contextual reranking`

### 04 · Web search

- `"adjacent chunks" "reranking" retrieval effective neighbor contextual window retrieval bridge question RAG 2026 site:arxiv.org`
- `site:arxiv.org 2026 RAG neighborhood chunks expansion neighboring chunks scoring retrieval cost context compression`
- `site:arxiv.org "question-answer pairs" long dialogue retrieval turn indexing reranker 2025 2026 compression`

### 05 · Web search

- `site:arxiv.org binary embeddings "small" datasets retrieval bit quantization semantic search reranking 2025 quality tradeoff retrieval embedding compression`
- `site:arxiv.org 2026 "binary" "retrieval" low-bit vector quantization small corpora RAG benchmark sign quantized vectors CPU`
- `site:aclanthology.org 2025 quantization binary embeddings dense retrieval search asymmetric reranking`

### 06 · Web search

- `site:arxiv.org "binary quantization" embedding retrieval BEIR int8 cosine binary dense retrieval benchmark 2026`
- `site:arxiv.org "retrieval" "binary embeddings" scalar quantization embeddings NDCG retrieval 2025 2026`
- `site:arxiv.org embedding quantization vector search "BEIR" binary compression float query 2026 TurboQuant`

### 07 · Web search

- `site:arxiv.org embedding retrieval contextualized document embeddings intra-document late chunking 2025 2026 contextualized retriever SOTA`
- `site:openreview.net 2025 retrieval contextual document embedding late chunking RECOMP provence reranking context compression`
- `site:aclanthology.org provence efficient context pruning reranking 2025`

### 08 · Web search

- `site:arxiv.org Provence efficient context pruning reranking provence 2 2025`
- `site:arxiv.org HippoRAG 2 ICML 2025 graph knowledge retrieval costs QA code`
- `site:arxiv.org late chunking contextual chunk embedding mean pool training 2024`

### 09 · Web search

- `"question-answer pairs" "dialogue" retrieval indexing compressed memories neighboring turns ranking conversation budget 2026`
- `"adjacent turns" "reranker" retrieval conversation lifelong memory dialogue history effective unit 2026`
- `site:semanticscholar.org "conversation" "retrieval" "pairs" ranking turn long-term question response evidence`

### 10 · Full-text literature search

- `learned reranking retrieval neighboring context adjacent chunks conversation query relevance context budget cost marginal diversity dialogue response pairing retrieval-augmented generation`
- `budget-constrained greedy submodular retrieved chunk expansion context assembly select adjacent evidence marginal utility per token RAG compressor`

### 11 · Web search

- `site:github.com/hakari-bench/hakari-bench HAKARI dense quantization GitHub`
- `site:github.com "SpectRAG" "Sahinoglu" SpectRAG multi-hop retrieval`
- `site:github.com "LMVU" "Marginal Viewpoint" 2610.29234 "RAG"`
- `site:github.com "Ananto" "Bala" budgeted submodular context packing answer-in-context reader`

### 12 · Web search

- `site:github.com "structured dialogue refinement" Issue Ubuntu-RAG Wu dialogue graph`
- `site:github.com "semantic continuity-aware retrieval" SCAR langlois book retrieval`
- `site:github.com InSeNT contextual text embedding benchmark Context is Gold`
- `site:github.com provence retrieval pruner NAVER Provence DeBERTa pruning context`

### 13 · Web search

- `site:aclanthology.org Context is Gold to find the Gold Passage InSeNT Conti`
- `site:openreview.net "Provence: efficient and robust context pruning" ICLR 2025`
- `site:aclanthology.org Provence Chirkova context pruning reranking 2025`
- `site:semanticscholar.org HAKARI Bench Tateno SpectRAG Sahinoglu retrieval context budget`

### 14 · Web search

- `"Learning Marginal Viewpoint Utility for Budgeted Evidence Selection in RAG" github code LMVU "Duan"`
- `"Structured Dialogue Refinement" Ubuntu-RAG "github" Bin Wu release`
- `"Context is Gold to find the Gold Passage" InSeNT 2026 proceedings`

### 15 · Web search

- `site:arxiv.org "binary" "LoCoMo" embedding quantization compressed memory agent binary keys vector index small devices`
- `site:arxiv.org "quantization" "LoCoMo" embedding int8 retrieval vector database binary efficient on-device memory 2026`
- `site:arxiv.org "memory retrieval" binary embeddings low-bit long-term chat retrieval index small devices retrieval memory quantization`

### 16 · Web search

- `"binary quantization" "LoCoMo" conversation retrieval embedding sign bit long term memory search "embeddings"`
- `"1-bit" "LoCoMo" embedding index compression quantization agents binary vectors retrieval conversational memory`
- `"quantization" "LoCoMo" memory "embeddings" "bits" retrieval agent memory -model weights`

### 17 · Web search

- `site:arxiv.org "MemCode" "discrete" retrieval embeddings compression conversation memory LoCoMo quantization low-bit sign-bit`
- `site:arxiv.org memory retrieval LoCoMo "marginal utility" token budget turn-level episodes ranking prompts rerank diversity conversation evidence`
- `site:arxiv.org retrieval conversational memory "reranking" "token budget" history pairs neighbors evidence loCoMo retrieval only context processing`

### 18 · Web search

- `site:arxiv.org "agent memory" conversational "retrieval" "neighbor" budget diversity evidence pack turn-level relevance marginal gain ranker`
- `site:arxiv.org "LoCoMo" "diversity" "token budget" memory retrieval-packing diversity evidence relevance retrieval read time`
- `site:arxiv.org "LoCoMo" "token budget" evidence adjacency retrieved turns topics chronological expand replies pair memory learning`

### 19 · Web search

- `site:aclanthology.org "Binary Passage Retriever" asymmetric query embeddings ranking question Yamada 2021`
- `site:huggingface.co/blog embedding quantization query floating point binary rescoring code sentence-transformers 2024`
- `site:arxiv.org "binary" asymmetric query dense retrieval sign dot product float index memory retrieval on-device reranking`

### 20 · Web search

- `"neighbor" "LoCoMo" retrieval "rerank" dialogue adjacent turns retrieval graph memory embedding top-k performance`
- `"LoCoMo" "adjacent" "reranking" retrieval question answer turns pair previous next speaker conversational memory`
- `site:arxiv.org "LoCoMo" "MMR" memory search diversity query-aware residual turn conversation retrieval MMR gain`

## Public implementation checks

From `/home/seokjoo`, the following read-only shell commands looked up advertised HEADs. The first lookup failed to resolve the host inside the restricted shell. The two loops then used an authorized network-enabled shell. The table lists the returned revisions. No branch, commit or other repository data was modified.

```sh
git ls-remote https://github.com/scarmethod/SCAR.git HEAD
for repo in illuin-tech/conteb scarmethod/SCAR naver/bergen nayanananto/Diagnostic-for-Budget-Constrained-Multi-Hop-RAG SightAndCite/SpectRAG hakari-bench/hakari-bench OSU-NLP-Group/HippoRAG jina-ai/late-chunking; do printf '%s ' "$repo"; git ls-remote "https://github.com/$repo.git" HEAD; done
for repo in hank08819/LAQ eliguo/AdaGATE; do printf '%s ' "$repo"; git ls-remote "https://github.com/$repo.git" HEAD; done
```

| Public repository | HEAD on review date |
|---|---|
| [illuin-tech/conteb](https://github.com/illuin-tech/conteb) | [`eb12f70a48f6e2a3adecee6a3d509440aebea3c3`](https://github.com/illuin-tech/conteb/commit/eb12f70a48f6e2a3adecee6a3d509440aebea3c3) |
| [scarmethod/SCAR](https://github.com/scarmethod/SCAR) | [`8d17f086b90822cec306240ea6fd0a163ee8e9b8`](https://github.com/scarmethod/SCAR/commit/8d17f086b90822cec306240ea6fd0a163ee8e9b8) |
| [naver/bergen](https://github.com/naver/bergen) | [`eb8ec046eb6cf08be95b035b2d3bcc4b241ff212`](https://github.com/naver/bergen/commit/eb8ec046eb6cf08be95b035b2d3bcc4b241ff212) |
| [nayanananto/Diagnostic-for-Budget-Constrained-Multi-Hop-RAG](https://github.com/nayanananto/Diagnostic-for-Budget-Constrained-Multi-Hop-RAG) | [`9247aa6b12e2999326ecf186704e05e59f41aff6`](https://github.com/nayanananto/Diagnostic-for-Budget-Constrained-Multi-Hop-RAG/commit/9247aa6b12e2999326ecf186704e05e59f41aff6) |
| [SightAndCite/SpectRAG](https://github.com/SightAndCite/SpectRAG) | [`c9599c455b52a53a8c58743dc2fc91332a25c857`](https://github.com/SightAndCite/SpectRAG/commit/c9599c455b52a53a8c58743dc2fc91332a25c857) |
| [hakari-bench/hakari-bench](https://github.com/hakari-bench/hakari-bench) | [`8d8c8ee8d608086a0e897979af60e3878c4ccb76`](https://github.com/hakari-bench/hakari-bench/commit/8d8c8ee8d608086a0e897979af60e3878c4ccb76) |
| [OSU-NLP-Group/HippoRAG](https://github.com/OSU-NLP-Group/HippoRAG) | [`d5c8329422e0a0b834a15874545cb6a74b4f9b26`](https://github.com/OSU-NLP-Group/HippoRAG/commit/d5c8329422e0a0b834a15874545cb6a74b4f9b26) |
| [jina-ai/late-chunking](https://github.com/jina-ai/late-chunking) | [`1d3bb02bf091becd0771455e4e7959463935e26c`](https://github.com/jina-ai/late-chunking/commit/1d3bb02bf091becd0771455e4e7959463935e26c) |
| [hank08819/LAQ](https://github.com/hank08819/LAQ) | [`833ec5a965af8ad780e1a66294fc9ff7bbe9ea15`](https://github.com/hank08819/LAQ/commit/833ec5a965af8ad780e1a66294fc9ff7bbe9ea15) |
| [eliguo/AdaGATE](https://github.com/eliguo/AdaGATE) | [`2c590a39f978bceff81a00e949c7f60e53c4ec46`](https://github.com/eliguo/AdaGATE/commit/2c590a39f978bceff81a00e949c7f60e53c4ec46) |

Repository checks were limited to web-visible documentation and public revision IDs. A README, model card or implementation may cover only part of a paper.
