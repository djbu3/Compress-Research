# Store together or retrieve together?

**Decision. Keep the simple event writer for compact text. Keep the lossless normalized transcript when storage allows it.** None of the new mathematical selection rules reached the threshold for replacing the existing event policy. The strongest result is an explanation for why a policy can preserve more complete evidence and still deliver less of it.

[Explore the measurements offline](EXPLORER.html) · [Results](RESULTS.md) · [Derivation](MATH.md) · [Mechanism checks](MECHANISM.md) · [Experimental record](EXPERIMENTS.md)

## Practical choices

These are retrospective choices for short text dialogues. The comparison uses seven previously examined LoCoMo histories. Each score is the mean of the per-history percentages of positive questions for which a complete documented route is present.

| Use case | Policy | Stored tokens | Packed bytes including keys | Full | At 256 |
|---|---|---:|---:|---:|---:|
| Severe constraint | Dated events, density priority, 1,000 hard cap | 998 | 1,681 | 14.99% | 14.40% |
| Medium constraint | Dated events, diversity priority, 3,000 hard cap | 2,996 | 5,474 | 37.57% | 29.48% |
| Practical compact default | Dated events, diversity priority, 6,000 hard cap | 5,621 | 9,509 | 64.24% | 46.69% |
| Preserve all generated events | Append dated events | 5,711 | 9,620 | 64.98% | 47.28% |
| Greater fidelity | Append dated atomic statements | 10,495 | 15,343 | 80.14% | 54.59% |
| Highest preservation | Reversible speaker and date encoding | 17,907 | 26,882 | 99.54% | 63.08% |

This table uses a common retrieval policy with no persistent vector keys. Decode the state, form overlapping same-report-date pairs, keep singletons for isolated records, shortlist up to 32 units by BM25, rerank with the MS MARCO MiniLM cross-encoder and deliver a deduplicated prefix. Bytes include a four-byte length and DEFLATE. The model is a shared deployment dependency. Original image fields and formatting are outside the normalized transcript. The 1,000-token policy is the previous density reference. The development decision across all caps favored diversity. Their small low-cap difference cannot establish a winner.

For a hard cap, build one independent report per incoming session, stamp its lines, append them to the decoded retained lines and greedily admit the highest priorities that fit with all headers. Preserve order. Diversity discounts words already visited by the priority rule. No benchmark questions, historical reference ledger or future incoming sessions are needed. [Writer](provenance/writer.py) · [Selection](inputs/src/store.py) · [Retrieval implementation](ce/src/matched_ce.py). If latency is the binding constraint at 1,000, start with single-record retrieval. Density events reached 14.29% at 4.19 ms median for singles versus 14.40% at 5.64 ms for pairs on the warm Spark benchmark.

**Cost per useful unit.** Uncapped events preserved 11.38 percentage points of the reference distribution per 1,000 serialized tokens and delivered 8.28. Atomic records achieved 7.64 and 5.20. The normalized archive achieved 5.56 and 3.52, with zero generator maintenance. Events consumed 1,106 writer tokens per update and atoms 1,212, each one generation and zero semantic verification calls. These ratios depend on workload and are not marginal returns. A high ratio at severe compression can coincide with losing most of the information.

### If retrieval keys can be stored

Under the frozen diversity rule at 6,000, E5 singles delivered 48.94% at 256 with 297,838 packed bytes including keys. Pair reranking used 9,509 bytes at 46.69%. Among broader prior controls, E5 single-plus-pair scoring reached 52.24% for uncapped events with 565,906 key bytes alone. The raw lift variant reached 64.08% at an average of 88.78 cross-encoder evaluations and 487,680 key bytes. These are exposed, higher-cost options. [Additional verified controls](tables/extra.csv)

## The finding

Imagine two required lines in one session. Keeping each independently half the time preserves both one quarter of the time. Keeping the entire session half the time doubles that chance. Now suppose an irrelevant higher-ranked line in that session also comes along and only two lines fit. With independent admission, there is a one-in-eight chance of delivering both requirements. With shared admission there is none. The record order never changed.

This produces a testable prediction. Where tasks need several records from the same group, grouping can help. Where each needed record comes from a different group, the storage gain disappears and conditional context competition can reverse the effect. An exact calculation separates survival, the compulsory cost of other hits in surviving target groups, and the distribution of remaining competition. The last term can help at short budgets. The decomposition handles fixed ranks. Actual corpus-dependent BM25 provides a separate check.

* **LoCoMo.** At half marginal inclusion, sharing raw admission by report date improved complete preservation by 6.50 points. The gain at 256 was only 1.20 with MiniLM and 1.80 with E5. The calculation accounts for alternative witnesses and contradictions.
* **LongMemEval-S.** Shared session admission gained 1.24 points in exact complete marked-message storage and lost 1.48 points at 256 with fixed lexical scores. Recomputed BM25 on 64 antithetic tape pairs lost 1.59 points. Only 32 of 420 eligible cases had same-session requirements that could improve joint survival.
* **HotpotQA.** On a previously unopened validation file, shared article admission gained 4.67 points in storing all annotated support sentences. At 256, it gained 1.68 points on cases with repeated support in an article and lost 0.54 on the remaining cases. Overall it lost 0.17 at 128 and gained 1.55 at 512. These are fixed lexical results. This transfers the mechanism to a different annotated task. It does not validate a lifelong writer.

## What survives skeptical review

The practical advance over B1 belongs to the earlier event writer. This study verifies the gain under equal search, identifies the small remaining room for retrieval at tight storage, and tests the failure of simple co-admission as a general principle. The budget calculation is closely related to [probabilistic ranking](https://people.iiis.tsinghua.edu.cn/~jianli/paper/vldbj-ranking-final.pdf#page=10). [EMBER](https://arxiv.org/abs/2606.05894) already treats pre-query retention as a design target. [QESChunker](https://arxiv.org/abs/2610.36557) addresses joint evidence through index grouping. The [literature map](LITERATURE.md) and [detailed comparison](papers/PREFIX.md) explain the overlap.

**Publication judgment.** This is a mechanism study and a useful negative result. Evidence for a paper includes a signed, independently checkable decomposition, a successful advance prediction on unopened data, a failed attempted remedy, matched search controls, and a separate exact pruning result on controlled instances. Evidence falls short of a general new algorithm or ICML-ready validation. A skeptical reviewer should worry about annotation incompleteness, the artificial thinning law, few independent histories, an unknown future demand model, single-language text, and imperfect scales of generator and reader. The strongest competing explanation for poor pair returns under severe caps is simply that the writer left little recoverable evidence. The measured rescue counts support that explanation. AI readers can share systematic errors. Independent human review of contested and newly sampled routes remains necessary.

**Next improvement.** Target acquisition before refinement of the solver. At 1,000 tokens, about 35 points never had full support even in uncapped events, 33 more never achieved it under density admission and 17 lost it later. Test a writer that can keep a verbatim exception for a vulnerable time, entity relation or modality at the expense of a redundant paraphrase. Its deciding quantity should be how often the exception completes a previously incomplete route on independent development data, including its retrieval cost. This is an untested direction. No benchmark labels should be available to that writer.
