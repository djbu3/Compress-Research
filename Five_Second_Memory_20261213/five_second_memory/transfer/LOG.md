# Natural-language transfer record

The work is private and AI-authored. No human audit. Prior archives show all available LoCoMo, LongMemEval-S and HotpotQA distractor validation histories were exposed. PersonaMem 32K lacks validated supporting spans. BEAM has an exposed single conversation with no verified source-ID mapping. We will reserve MuSiQue-Ans dev behind --final, using the release annotations as a retrieval proxy. No QA, training or inference. All tests and debug runs are CPU-only single-thread timed out at seven seconds. No scoring on reserved datasets before a frozen manifest.

Public metadata request denied DNS in restricted shell (curl exit 6), retried after approval. Corpus download will be checksum-verified without examining the documents.

12:16 UTC. The unauthenticated public fetch succeeded. `bash fetch.sh` reports 2,417 rows, 30,439,728 bytes and matching SHA-256 across the two mirrors. No item read or selected for development. No query plan depends on scores. The parent has approved invented smoke tests and development sanity checks only. Prospective cost is 1–4 CPU seconds per invocation, always limited to 7 seconds for smoke and development.

12:17 UTC. Initial invented lexical ranking controls passed in 0.13 s. The preregistered transfer measures for MuSiQue are complete at five and 512 tokens. Added a label-flip canary and exact prefix boundary test before opening any data.

12:18 UTC. Invented transfer smoke passed with a fresh process wall time of 0.62 s. LoCoMo smoke will use the first six questions of 26 only, checking each policy and signed evidence grade against the saved singleton ranks.

12:19 UTC. LoCoMo first-six 26 smoke completed in 1.33 s. All three memories matched dense judgments, ranks and token accounting on their scored rows. The parent approved a development timing window for histories 26, 30 and a 32-invented-pool stress test. Each remains under the seven-second debug guard.

12:20 UTC. Both timed development checks passed. 26/30 across three memories with dense, pair and lexical orderings took 3.38 s wall, 3.32 CPU s, 164,176 KiB peak RSS. 32 invented pools took 0.62 s wall, 0.62 CPU s. Next compare all 30 pair delivery rates with the historical developer split. The comparison uses 10,000 paired bootstrap samples and a single frozen seed of 200617.

12:21 UTC. Aggregation smoke on six-item LoCoMo slice in 0.23 s and 32 invented pools in 0.32 s. Next compare the 30 preregistered archived control rates in a short report-only process.

12:21 UTC. All 30 archived BM25-pair-plus-CE rates matched the original summary at absolute tolerance 10⁻⁸, for all ten measures on each of three memories. Report-only process cost 0.36 s. No final questions, gold labels or aggregates have been inspected. Summary rows ending in policy currently exercise an identity placeholder.

Estimated final costs before any additional method are 20–50 single-thread CPU seconds for all three LoCoMo representations and 5–20 seconds for 256 MuSiQue pools. These ranges are projections. They exclude the network download and reuse previously computed CE and embedding weights and scores. Each planned --final invocation has a 180-second wall guard. A final invocation is a validation run, not a five-second experiment.
