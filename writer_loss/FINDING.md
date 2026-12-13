# Learning what a memory writer forgets

**A detector can learn a verifier's decisions and still choose the wrong details to save.** In these histories, predicting that a turn contains an omission was a poor substitute for predicting whether adding it would restore complete, retrievable evidence.

## What to use now

Keep the existing event writer for compact memory. Move directly to the atomic writer when about 10,500 tokens are affordable and factual preservation matters most. If retaining the source is acceptable, reversible dialogue storage still preserved and delivered the most evidence, with zero generative write calls. That option is lossless only for the normalized text. It does not perform semantic consolidation.

| Practical operating point | Mean tokens | Full support | Complete at 256 | Logical model tokens per update |
|---|---:|---:|---:|---:|
| Event draft | 5,711 | 64.98% | 47.28% | 1,106 |
| Draft + content-word count | 8,447 | 69.76% | 49.90% | 1,106 |
| Draft + longest affordable turns | 8,482 | 70.16% | 49.63% | 1,106 |
| Atomic writer | 10,495 | 80.14% | 54.59% | 1,212 |
| Both writers, unfiltered | 15,898 | 85.17% | 60.80% | 2,318 |
| Reversible dialogue | 17,907 | 99.54% | 63.08% | 0 |

The two intermediate rules are exploratory. They were added after seeing a strong association with turn length. Their differences are too small for a reliable winner. Both use verbatim exceptions that can be long or context dependent. At similar storage the costlier 8B-checked atomic additions reached 70.25% and 48.89%. There is little evidence here for paying their extra inference cost. All percentages use the same seven exposed LoCoMo histories, question-only BM25 and an identical top-32 cross-encoder. The historical event and atomic delivery figures of 51.76% and 60.28% used other retrieval settings.

## What changed when we removed the cap

The original 68.02% never-acquired rate combined failure to write with failure to admit records. Without a global storage cap, **34.67% still never achieved complete event support**. At first eligibility 62.16% had complete evidence. A further 3.17% gained support later and 0.34% had previously held support disappear by the end. Four affected questions trace to a single conflicting purchase date. Every event generation stopped before the output limit. The atomic writer covered 201 of 352 final event misses, while 53 demands were uniquely supported by events. This points to a real representation problem alongside constrained admission.

## Why the learning attempt fell short

1. **The supervision is noisy and the target is different.** On affordable turns E3 distinguished the checker's omissions with 0.735 AUC. For identifying a turn that alone repairs at least one missing evidence set it reached 0.508. The difference averaged 0.229 [0.196, 0.260] across histories. At equal charged length, the latter AUC fell to 0.400. Learning that any detail is missing ignores future relevance, whether the detail will recur, and which other records it requires.
2. **Useful details often need more context.** The 170 individually useful affordable turns averaged 46.45 tokens against 28.89 for others. Dividing by a cost penalty reduced E3's opportunity AUC to 0.423. Dropping the penalty only raised full support from 66.23% to 66.77%. A label-aware feasibility check found that 163 distinct single-turn repairs would fit simultaneously. E3 bought lines supporting seven such gains plus six combination gains. That offline comparison uses the evaluation labels and cannot serve as a deployed policy.
3. **Additional text changes retrieval.** E3 gained 1.24 points of full support over E0 [0.63, 1.86], while delivery at 256 fell 1.17 points [−2.16, −0.26]. A diagnostic removed the additions after ranking and filled freed space with original event records. Only two of 25 lost deliveries returned. Filtering restored all seven losses with the dense singleton ranker, which leaves relative scores of unchanged passages intact. New adjacency, lexical corpus statistics and shortlist competition remain possible causes. This intervention does not isolate them individually.
4. **Synthetic training transferred unevenly.** The graph-only control reached 69.18% full and 49.03% delivered, above E3 by 2.96 and 2.93 points. Its gains over the deterministic E1 were 1.46 and 1.39 points, below the prespecified two-point hurdle. Blending real teacher labels with synthetic examples yielded 65.82% and 46.19%. Adaptive and random second waves both ended at 65.73% and 46.22%, with identical per-history rates. The two policies chose identical additions in 193 of 202 sessions. This tests one round and one weighting, with a weak teacher.

## The most useful lead

An exploratory predictor using five simple comparisons between a **known proposition** and the draft reached 0.834 AUC on 152 synthetic claims where two AI readers agreed. In the sampled LoCoMo atomic proposals the corresponding score was 0.806 on 37 judged grounded and 0.708 on all 42. A count of unseen words scored 0.700 on all 42. Applying the learned score to purchase actual atomic proposals yielded 68.87% full and 47.88% delivered, compared with 68.97% and 48.92% for the simple count. These comparisons vary the population and should not be interpreted as a causal estimate of the cost of hallucination.

**Next experiment.** Generate a graph with alternate descriptions and short dependent evidence sets, then vary exactly one corrective clause at a time. Train on the change in complete support *after* that intervention, including changes in retrieval and explicit contradictions. Hold out entire graph families. Use a fixed independent grounded-proposal check before assigning value. Require improvement over length, count, and the graph-only policy on new conversations with independent human review. A concrete protocol is in [the mathematical note](MATH.md).

## Publication decision

No tested learned policy reached the original target of at least 78.14% full preservation within about 7,139 tokens. The best measured result within that allowance reached 67.71% with both writers and online verification. No evidence here supports retraining a large writer at scale on these omission flags. This is a useful negative result and a measurement method. Omission detection and generation-time memory improvement have close precedents. The most defensible research lead is the divergence between imitation of a local omission score and measured repair of future evidence. It needs stronger independent labels, new writers, unexposed histories and a controlled replication. This study trained small policies around a frozen writer. It did not fine-tune the writer or generate QA answers.
