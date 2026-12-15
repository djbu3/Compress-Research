# Literature and scope of the contribution

The [campaign review with links to primary sources](../runs/e4b-spark-20261214/RELATED_WORK.md) preserves the original literature search and the evolution of the novelty assessment. This handoff makes no priority claim.

| Question | Closest competing explanations in the review |
|---|---|
| Why does an answer fail after retrieval? | Compositionality gaps, controlled distractors, entity tracking, binding and post-retrieval assembly already separate several stages. The event inventory can be wrong even when passages are present. |
| When can a model predict its own failure? | [Probing-RAG](https://arxiv.org/abs/2410.13339) and [Knowing Before Answering](https://arxiv.org/abs/2608.27661) motivate comparisons with retrieval sufficiency and confidence. Difficulty estimation alone cannot demonstrate successful routing. |
| Is a hidden representation itself new memory? | [MemoryLLM](https://arxiv.org/abs/2402.04624) and [M+](https://arxiv.org/abs/2502.00592) already investigate stored latent memory. The current probe reads an existing model at a particular prompt position. |
| Does geometry establish a mechanism? | [A*-Thought-V2](https://arxiv.org/abs/2609.07821) and its [implementation](https://github.com/AI9Stars/AStar-Thought) concern reasoning dynamics. This study measured a different axis, depth at the same token. [Binding IDs](https://arxiv.org/abs/2310.17191), [causal alignment](https://proceedings.mlr.press/v236/geiger24a.html) and [Patchscopes](https://arxiv.org/abs/2401.06102) motivate the donor and intervention controls. |

The most plausible narrow contribution is a reproducible challenge to transferring a state edit across actions, paired with a natural test separating shared difficulty from instruction selection. A layer-wise correlation, a successful donor transplant and the squared-error identity are each insufficient novelty claims. A future paper would need replicated predictions on externally held-out sources, stronger calibration and fixed-policy baselines, and evidence across model families. Luna and Qwen did not replicate the internal Gemma measurements.
