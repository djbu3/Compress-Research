# Frozen text-only controls

Primary purpose is to measure whether selecting from the same visible observations can discriminate direction and order. The controls receive a list of record strings and query strings. No IDs, graph, reference labels, dates outside the strings, discarded history or answer text are available. A wrapper calling these functions for a time prefix must pass only its retained prefix. Every item stays in storage. The runner rebuilds all indexes and keeps no persistent per-history keys.

Before any model runs, compare the following controls on the same inputs.

* bm25 uses positive IDF log((N+1)/(df+.5)), k1 1.5, b .75, repeated query terms counted, lowercase Unicode letter and digit runs.
* dense uses the cached sentence-transformers/all-MiniLM-L6-v2 in eval mode with mean pooling over visible attention-mask tokens, unit normalization, cosine product and the documented 256 wordpiece limit.
* hybrid uses reciprocal rank fusion over both full rankings with constant 60 and one-based ranks.
* ce uses cross-encoder/ms-marco-TinyBERT-L2-v2 over the top ten hybrid candidates. Feed query first and document second. Order by the scalar logit. The rest stay in hybrid order. Candidate counts and the fusion constant are fixed before scoring. No finetuning or query augmentation.

Use CPU float32, one thread and eval mode. Stable ties retain incoming order except within the shortlist, where they retain hybrid rank. Time shared model loading separately from preprocessing/indexing, search and reranking. Return full permuted indices per question and independent effective costs for each arm, counting all its shared components. Do not add overlapping arm times when calculating total elapsed time. No stored-state token bound. Grade using only the caller's independent protocol. A better single-hop score alone cannot support any claim about direction or multihop retrieval.

Hypothesis. Semantic matching should improve single-edge recall when surface vocabulary differs. It may remain poor on strict ordered paths where competing requests contain the same terms. Failure to improve strict ordered recall over the strongest lexical control leaves the second part plausible without proving that the encoder is order blind. The paired question intervention must check the actual emitted sequence.
