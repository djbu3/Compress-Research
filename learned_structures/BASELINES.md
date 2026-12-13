# Baselines and access to information

The six earlier studies motivated a change of task. Their fixed-cap writers often failed at acquisition, while their most useful text index depended on dialogue structure. Loss prediction scored against the verifier did not demonstrate restoration of the whole path. In study six a symbolic executor received external parsing, and broad retrieval could conceal confusion between reversed paths. The new comparison asks who actually supplies the edges and the order. [Prior study map](research/LITERATURE.md).

## Factorized systems

Each system gets only the time stamp and strings during writing and the question plus its own stored memory during retrieval. All structured systems have a fixed schema, an append and deduplication operator and the same supplied temporal executor. Mentions are marked with @. The model sees identical placeholders in their places, plus ordinary words and punctuation. It must select source and destination positions among up to three names. The question has a single marked anchor. The training pairs teach the directed edge or the ordered program, never the output of the traversal. Scalar seeds displayed for deterministic controls are bookkeeping labels.

| ID | How a record and program are produced |
|---|---|
| oracle | Receives the true edge and true program. Exact extraction and execution upper control only. |
| hand | Grammar-specific rules for visible wording, competing participants, kin direction, polarity, month and reverse order. Knows training synonyms. |
| linear | Prior normalized token-count linear path design extended to both modules with separate heads for the new slots. No bigrams or order features. Refit from scratch. |
| cnn | Two convolutions of width three with GELU and 24 channels, masked max pooling, direct program slots. |
| transformer | One self-attention encoder layer, width 24, three heads, learned positions, feed-forward width 48, zero dropout, same pooling and slots. |
| near | Nearest labeled training template by token Hamming distance. Wildcards at annotated non-kin relation positions. Copies visible keys and uses template slots and orientation. Training table occupies 109,056 array bytes plus vocabulary. |
| ptrClass / ptrCopy | Convolutional tagger with per-token background and three role classes. Decode class or copy selected word, without artificial masking during training. A family trigger always maps to the shared parent relation. |
| ptrMask / ptrClosedMask | Tagger trained with the two non-kin roles hidden on a random half of examples. Same parameters verified before scoring. Copy the original word or take the predicted category. |
| ptrRandom | Matched count of random masked positions excluding marked entities. |
| ptrKeyRule | Same learned models as ptrMask. If unfamiliar tokens occur, take the first on the writer side and all on the reader side, otherwise keep the learned selection. |
| shuffle | Development CNN with target rows permuted as a negative control. |

The tagger emits the strongest role-versus-background position for each report. It collects all non-background positions in a question and reverses them if its orientation head so indicates. The latter only has to choose between two permutations. Literal grading represents each non-kin relation by its true writer word. Classification grading represents it by the correct fixed category. No mapping is supplied to either executor. Query alignment across unrelated names is intentionally impossible without extra information. A reported relation may be incorrect even when an endpoint happens to coincide. The separate untyped metric addresses this.

## Unparsed controls

Random order is seeded by a hash of the query. Name-only sorts by presence of the anchor. Length-only puts short records first. BM25 uses k1 = 1.5 and b = 0.75. Dense uses all-MiniLM-L6-v2. Hybrid uses reciprocal rank fusion. The cross-encoder (ce) reranks the leading ten fused candidates using MS MARCO TinyBERT-L2-v2. See the [model revisions and tests](textbase/README.md). Only the raw strings and original question enter these rankers. A retrieved report is credited with its correct interpretation. Their exact measure uses a prefix of true length supplied by the evaluator. They do not have synthetic supervision, explicit graph joins or a learned stop criterion. Ranking numbers are context for the task. A difference against a structured system cannot identify which design choice caused it.

## Capacity, compute and training budget

All tiny learners use 768 training rows per module, five passes at batch size 48, Adam, 80 steps for each of writer and reader. The seed-17 fit uses 17 for writer and 18 for reader. Replication changes this pair to 53 and 54. Rates are .012 and .006. Convolutional training pads inputs in the matched comparisons. Counterfactual and ordinary designs have the same number of training items, parameter count, tensor widths and optimizer steps. Pairing halves the number of unedited items. Residual reweighting adds a forward pass and the margin adds a loss. Extra trigger labels are available to the tagger and nearest-template system. Raw pretrained models are frozen and receive no adaptation. The task involves no generative calls, QA answers, prompts or LLM judgments.

The pooled CNN has 10,661 parameters, the orientation version 10,711 and the tag version 10,911. The last costs 43,644 bytes for FP32 parameters alone. Its original saved file including vocabulary and serialization is 50,917 bytes. The dense model has 22,713,216 parameters, and the reranker adds 4,386,049. With the specific familiar synthetic payloads, the full tagger file takes the same space as about 69 histories' savings over compressed raw text, ignoring software. Hence about 70 histories amortize this file against a raw store with zero model cost. The comparison is illustrative. Model code, process memory and indexing can dominate small deployments.

Only the serialized payload persists per user. Structured payloads are newline-delimited records in stable first-occurrence order including role keys, month and status. Raw payloads include repeated reports, dates, marking and line separators. Each payload is compressed independently with zlib level six. Token accounting applies directly to the full uncompressed state using the inherited Qwen tokenizer. Integer-coded states can use more tokens but fewer bytes than lexical keys. Retrieval charges use rendered facts or dated lines. The dictionary and dense matrices are regenerated only from the payload. They are ephemeral. No retained state refers to hidden historical text.

Write timing includes per-chunk prediction and compression, excluding training and truth evaluation. The structured load cost includes decompression, parsing and lookup construction. Raw load is the ranker's index-building time, omitting decompression. Structured query timing includes parsing in a batch, execution and memoized token counting. Raw timing includes ranking and query encoding as applicable, without grading. These are throughput estimates on a single CPU thread with different startup costs. They do not measure online tail latency.
