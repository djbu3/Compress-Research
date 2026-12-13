# Evidence retrieval, checking and optimization

These six studies separate four questions. Did the retriever reach the right source? Did the displayed text preserve every necessary fact? Did the reader use those facts? Did a more expensive algorithm improve the result enough to justify its cost? The numbers here are the authors' results. Today's local experiments use different systems and budgets.

## 1. LoCoMo, ACL 2024

[Maharana et al.](https://aclanthology.org/2024.acl-long.747/) evaluate QA, event summarization and dialogue generation over long conversations. The [public release and scripts](https://github.com/snap-research/locomo) provide ten conversations with many correlated questions per history. The paper's conversations average about 600 turns and 16,000 tokens and span up to 32 sessions. Those are paper-level statistics.

[Tables 2 and 3](https://aclanthology.org/2024.acl-long.747.pdf#page=7) report overall QA F1 of 51.6 for GPT-4 Turbo with a 128K context limit and 87.9 for humans. Doubling dialogue retrieval from 25 to 50 units raised overall retrieval recall from 76.7 to 82.7 but lowered GPT-3.5 Turbo answer F1 from 41.0 to 40.5. The count of units only approximates reader cost. A local ranking study should charge the serialized tokens, separate retrieval and QA outcomes, and show variation by history.

## 2. LongMemEval, ICLR 2025

[Wu et al.](https://arxiv.org/abs/2410.10813) organize 500 questions around five memory abilities and distinguish indexing, retrieval and reading. With round-level values on **LongMemEval-M**, adding extracted facts to the original index keys improved Recall@5 from 0.582 to 0.644 and GPT-4o top-five QA from 0.615 to 0.657. Replacing the keys entirely with facts reached 0.530 and 0.588. Extraction adds indexing work. Reader budget also mattered. The authors report degradation for Llama 3.1 8B beyond 3,000 retrieved tokens and continuing gains for GPT-4o above 20,000. [Table 3 and accompanying analysis](https://arxiv.org/pdf/2410.10813#page=9)

The [official code and cleaned-data notice](https://github.com/xiaowu0162/LongMemEval) and [retrieval metric script](https://github.com/xiaowu0162/LongMemEval/blob/main/src/evaluation/print_retrieval_metrics.py) matter for interpretation. The latter includes all-evidence recall and excludes abstention questions. Our transfer check uses the smaller cleaned S release, scores evidence against record and token prefixes and does no answer generation. A session hit can point to a different message in that session.

## 3. SCALE-QA and TSIM, EMNLP 2026

[Feng et al.](https://aclanthology.org/2026.emnlp-main.1550/) test interleaved conversational episodes with 3,000 questions. Their [SCALE-QA repository](https://github.com/LordTARN1SHED/SCALE-QA) accompanies a method for reconstructing episodes before retrieval. The work distinguishes covering the evidence across the retrieved set from containing it within a single unit.

Their **transductive** LongMemEval-S diagnostic used Gemini 2.5 Flash and a GPT-4o judge for 500 responses. All-evidence recall used 470 questions. In [Table 23](https://aclanthology.org/2026.emnlp-main.1550v2.pdf#page=18), TSIM reached 84.04% all-evidence recall and 71.0% judged accuracy at 4,723.5 mean context tokens. BM25 over fixed chunks reached 65.74% and 61.2% at 4,616.3. BM25 with official session boundaries reached 76.60% and 74.4% at 13,086.5. These rows differ in available boundaries or context allocation. The separate [systems replay in Table 24](https://aclanthology.org/2026.emnlp-main.1550v2.pdf#page=18) reports retrieval medians of 141.093 ms for TSIM and 21.478 ms for standard RAG, with indexed text factors of 2.087 and 1.056. Reconstruction can trade substantial retrieval effort for better coverage. Local results on short prefixes cannot be ranked against this diagnostic directly.

## 4. MemGov, AACL 2026

[Christou et al.](https://aclanthology.org/2026.aacl-long.246/) impose pairwise must-link and cannot-link constraints on candidate sets, then produce a repaired selection or a certificate of obstruction. I could verify the paper and its analysis descriptions but could not verify a public implementation. [Figure 4](https://aclanthology.org/2026.aacl-long.246.pdf#page=8) attributes 70–92% of runtime to agentic atomization and about 62–69 ms per case to the governance layer in that experiment.

In the first 50 LongMemEval-S questions, increasing the retrieval depth from 5 to 100 raised evidence hits from 40% to 66% and answer-alias coverage from 24% to 48%. Detected unsafe merges stayed at zero and certificate coverage at 100%. [Appendix E and Table 6](https://aclanthology.org/2026.aacl-long.246.pdf#page=17) use 2,375 sessions and 60,609 memory objects. Certificates cover detected constraints and can include refusals. They do not establish truth, complete recall or downstream answer accuracy. Charge for extracting the constraints as well as solving them.

## 5. MiniCheck, EMNLP 2024

[Tang, Laban and Durrett](https://aclanthology.org/2024.emnlp-main.499/) train a document-grounded fact checker with synthetic examples. [MiniCheck code and models](https://github.com/Liyan06/MiniCheck) make a local verifier comparison feasible. The 770M-parameter Flan-T5 variant trained on 35K examples reached 74.7 mean balanced accuracy on LLM-AggreFact versus 75.3 for GPT-4. For the 13K test cases the authors estimated inference at USD 0.24 for MiniCheck using USD 0.80 per GPU-hour and USD 107 for GPT-4 at then-current API prices. [Tables 2–4](https://aclanthology.org/2024.emnlp-main.499.pdf#page=7)

Training, claim extraction and search for the right evidence carry additional costs. Conversational facts can span multiple turns, omit subjects or use relative dates. An efficient verifier needs calibration on the intended text before its outputs can stand in for an evidence audit. No MiniCheck run is implied by this comparison.

## 6. Learning to branch, NeurIPS 2019

[Gasse et al.](https://arxiv.org/abs/1906.01629) imitate strong branching decisions with a graph neural network over MILP variables and constraints. The [learn2branch implementation](https://github.com/ds4dm/learn2branch) retains an exact solver around the learned policy. Each benchmark used 100,000 training decisions. On medium set covering, time fell from 60.07 s with the default reliability branching rule to 42.48 s with the learned rule. Both solved all 100 runs. On medium maximum independent set the learned rule solved 82 of 100 at 192.91 s, versus 100 of 100 at 110.99 s for the default. Times are one-shifted geometric means over 20 instances and five seeds, including capped unsolved runs. [Table 2 and protocol](https://arxiv.org/pdf/1906.01629#page=7) and [hardware description](https://arxiv.org/pdf/1906.01629#page=15) report a Xeon Gold 6126 CPU and a Tesla V100 GPU.

This is a precedent for learning search decisions while preserving solver guarantees. It offers no empirical speedup estimate for memory selection. Before training such a policy, compare a deterministic baseline's objective, elapsed time and failure rate on the same candidates, including the cost of collecting labels.
