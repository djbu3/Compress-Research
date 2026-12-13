# When a retained witness fails to fit

Focused novelty check, 13 December 2026. Prepared **after** deriving the decomposition. See the [delivery design](../design/delivery.md), [single-set evaluator](../src/pgf.py), [Boolean extension](../src/boolean.py) and [search log](SEARCH.md). Literature results below are author reports. Numerical results of this project belong in the experiment tables.

**Verdict.** The rank calculation is a specialization of probabilistic database ranking. A weighted threshold is a classical reliability problem. What merits testing here is a narrower explanation. Coupling stored records can increase joint retention while forcing higher-ranked records into the prefix whenever support survives. Coupling the remaining competitors also changes the cost distribution even when its mean is fixed. The sign and size depend on the evidence, rank order and budget. A rank reversal in one example alone would be weak evidence.

## Direct derivation from prior work

[Li, Saha & Deshpande, PVLDB 2009](https://www.vldb.org/pvldb/vol2/vldb09-769.pdf) give generating functions for rankings over correlated possible worlds. In their [expanded manuscript, Theorem 1 and Examples 4–5](https://people.iiis.tsinghua.edu.cn/~jianli/paper/vldbj-ranking-final.pdf#page=10), leaf markers count selected members of subsets. For a target of fixed score, they mark higher scores by one variable, target presence by another and lower scores by 1. Coefficients give probabilities for each target rank. Their AND/XOR trees can encode an independent choice per cluster and simultaneous presence of every member of a chosen cluster.

Take a fixed nonempty set W of r required records. Resolve score ties once. Let P be the prefix of the original order through the last member of W. Each record has a fixed positive integer price. Mark each required leaf by $y z^{c_i}$, each other leaf in P by $z^{c_i}$ and all later leaves by 1. This is a monomial substitution after applying their construction with individual leaf variables. If G ranges over independently retained blocks, define $a_G=|W\cap G|$ and $s_G=\sum_{i\in P\cap G}c_i$. Then

$$L(y,z)=\prod_G(1-p+p\,y^{a_G}z^{s_G}),\qquad
\Pr(W\text{ delivered by }B)=\sum_{b=0}^B[y^r z^b]L(y,z).$$

A strict prefix succeeds exactly when every required record survives and the retained cost through the last one fits. Every factor with positive $a_G$ must contribute its selected term. Thus $[y^r]L=p^d z^{C+F}\prod_{a_G=0}(1-p+pz^{s_G})$ for d required blocks, required price C and price F of earlier nonrequired records in required blocks. Taking all singleton blocks yields the independent result. Unit prices yield top-k. This shows exactly how both the exponent and the forced price follow from prior technology. No general-purpose advance in generating functions is needed.

### Four evaluation interventions

Write I, X and J for conditional probabilities that the prefix fits, as implemented in [pgf.py](../src/pgf.py). Let E denote the total price of P outside W, including F. All records keep the same marginal p.

| Intervention | Joint probability | What changes |
|---|---:|---|
| Every record independent | $p^r I$ | Baseline |
| Group only the records outside W by their original blocks | $p^r X$ | Changes the shape of the competitor cost distribution |
| Also group required members within each original block, retaining separate coins for required and other members | $p^d X$ | Changes the number of decisions necessary for survival |
| Restore one coin for each original block | $p^d J$ | Conditional on W, higher-ranked companions in those blocks now enter for certain |

The delivery change is $p^r(X-I)+(p^d-p^r)X+p^d(J-X)$. Restoring required-block companions can only increase conditional prefix cost in this coupling, hence $J\le X$. The survival term is nonnegative. The background term can change sign. This is an ordered intervention comparison. For example, grouping required members first would credit survival with $(p^d-p^r)I$. The totals agree but the attribution differs. The two intermediate interventions use evaluation labels and are unavailable at write time.

At a given cut with $I>0$ and $0<p<1$, grouping wins exactly when $J/I>p^{r-d}$. If $C\le B<C+F$, independent delivery has positive probability whereas shared delivery is impossible, even when the survival multiplier is very large. At $B\ge C+E$ there is no competition. All these statements concern necessity relative to the specified W. A competitor can contribute to another sufficient set.

### What integration across budgets adds

Fix a common integer H at least C+E. For any nonnegative integer prefix cost Y, the sum of its CDF over budgets 0 to H equals $\mathbb E[(H+1-Y)_+]$, by counting the successful budgets for each realized Y. At this horizon the three conditional expected costs are $C+pE$, $C+pE$ and $C+pE+(1-p)F$. Consequently,

$$\sum_{B=0}^{H}(p^dJ_B-p^rI_B)
=(p^d-p^r)(H+1-C-pE)-p^d(1-p)F.$$

For $r=d$ the total is exactly $-p^d(1-p)F$. Grouping other competitors redistributes success along the budget axis without changing its total area. It may still improve success at a particular budget. This equal-weight sum has units of budget times probability. Normalizing by H+1 corresponds to an artificial uniform budget distribution. A handful of reported cuts cannot replace the full sum.

For **every** horizon h, including shorter ones, $\sum_{B=0}^h(X_B-I_B)\ge0$. To see this, replace independent competitors within one block of total cost s by a shared coin. Holding other blocks fixed, the old contribution lies in [0,s] with mean ps. The new contribution is 0 or s with the same mean. The chord bound for a convex function implies that its expectation cannot decrease. Apply this to $(h+1-Y)_+$ and repeat over blocks. This is a special case of [Kaas et al., ASTIN Bulletin 2002, comonotonic sums and convex order](https://doi.org/10.2143/AST.32.1.1015). It implies a nonnegative background effect for any nonincreasing nonnegative weights on budgets by summation by parts. It makes no such promise for an isolated cut. With one required unit and two earlier competitors grouped only with each other at p = ½, the unconditional changes at budgets 1 and 2 are +⅛ and −⅛. They cancel. These are deductions, separate from the registered empirical tests.

## Other mathematical antecedents

| Prior work | What it already resolves | Boundary in this experiment |
|---|---|---|
| [Yi et al., ICDE 2008](https://www.cs.bu.edu/~gkollios/Papers/ICDE08UTOPK.pdf) and [Hua et al., SIGMOD 2008](https://www.cse.unsw.edu.au/~lxue/sigmod08.pdf) | Efficient uncertain top-k and probabilistic threshold ranking. A tuple's chance of inclusion depends on the number of surviving better-scored tuples. | One specified complete witness, variable prices and aligned cluster inclusion produce a different success event from a most probable list or an individual rank threshold. |
| [Rendle, 2019](https://arxiv.org/abs/1912.02263) and [Dong Li et al., 2021](https://arxiv.org/abs/2106.10621) | In sampled recommendation evaluation, subsampling competitors can alter expected rankings of systems. The second paper relates sampled hit ratios to global ones via *different effective cutoffs*. | A fixed-size uniform competitor sample without replacement gives a hypergeometric count of better competitors. Independent Bernoulli thinning at equal p gives a binomial count for unit costs. Here the target itself can disappear, and its survival can force competitors. Random sampling describes an intervention on storage, distinct from estimating an unthinned score. |
| [Wu & Chen, IEEE Transactions on Reliability 1994](https://doi.org/10.1109/24.295016) | Reliability of a system triggered by a threshold of total integer component weights. | Conditional delivery is the complement of exceeding available slack. Given optional block weights, the finite convolution with truncation takes O(number of blocks × B) arithmetic and O(B) space. This is pseudopolynomial. |
| [Tran et al., PVLDB 2010](https://vldb.org/pvldb/vol3/R115.pdf) and [Fink, Han & Olteanu, PVLDB 2012](https://vldb.org/pvldb/vol5/p490_robertfink_vldb2012.pdf) | Conditioned stream aggregates, approximation methods and knowledge compilation for distributions of database aggregates. | Conditioning on one conjunction fixes a subset of independent variables here. General dependence can break the residual product and require more expensive compilation. |
| [Kimmig, Van den Broeck & De Raedt, Journal of Applied Logic 2017](https://web.cs.ucla.edu/~guyvdb/papers/KimmigJAL16.pdf) | Algebraic model counting generalizes weighted sums over satisfying assignments to semiring labels. | A Boolean support formula can use polynomial weights per independent variable. Use (1−p) for absence and $p z^{s_G}$ for presence. Account for skipped variables, whose integrated polynomial is generally different from 1. |

For multiple routes and conflicts, let $f_t$ be Boolean success on selected records through original rank t, $f_0=0$, and $Y_t$ the selected cost through that rank. Delivery equals $\sum_t(f_t-f_{t-1})1\{Y_t\le B\}$ by telescoping. A contradiction may induce a negative increment. [boolean.py](../src/boolean.py) tracks signed differences through a decision diagram. The same cost threshold must apply to both terms at t. This extends the evaluation without granting a universal sign to the single-set decomposition. Complexity depends on diagram width and budget. The single-set evaluator samples individual records independently in its baseline. The full Boolean implementation uses source-line coins, coupling any records split from one line. Check the sampling unit and eligible population before comparing percentages.


## Related retrieval and memory work, 2025–26

| Paper | Why it is close | What is different |
|---|---|---|
| [Zhao et al., QESChunker, 2026 preprint](https://arxiv.org/abs/2610.36557) | [``3–6](https://arxiv.org/pdf/2610.36557#page=3) use fitting question–evidence labels and retriever hits for supervised chunk design, then test complete-evidence recall under deduplicated atomic-block budgets with a fixed hybrid retriever. Across five corpora they report gains in nearly all settings. | Very close evaluation goal. Their optimizer selects boundaries under a weighted coverage surrogate. Our experiment keeps record boundaries and scores fixed, varying dependence of storage admission without question supervision. |
| [Cai & Zafarani, PACE, 2026 preprint](https://arxiv.org/abs/2608.25115) | Frontloads complementary evidence using a submodular coverage surrogate and changes reranking depth with workload. Reports recall gains and lower p95 latency under ranking pressure. | Adaptive read-time ordering is a plausible remedy if competition binds. It changes the fixed-order assumptions. |
| [Ju et al., CRUX, Findings EMNLP 2025](https://aclanthology.org/2025.findings-emnlp.1151/) and [Qing et al., UtilMem, EMNLP 2026](https://aclanthology.org/2026.emnlp-main.1639/) | CRUX evaluates context information independently of generation. UtilMem studies distributed evidence and distractor resistance across 1,717 cases and finds utilization can fail despite retrieval. | These support separating evidence access from use. A passage displaced from a prefix is unavailable even to a perfect reader. |
| [Amiraz et al., ACL 2025](https://aclanthology.org/2025.acl-long.892/), [Cuconasu et al., EMNLP 2025](https://aclanthology.org/2025.emnlp-main.1422/) and [Repantis et al., 2026 preprint](https://arxiv.org/abs/2605.27294) | Measure reader distraction, frequency of highly distracting passages near the top and effects of replacing competitors while holding lengths fixed. Cuconasu et al. find over 60% of queries encounter a highly distracting top-ten passage in their setting. | The cost F needs no reader or semantic distraction score. A fully benign passage can displace required content by occupying a slot. Conversely, a reader can fail even at F = 0. |
| [Tao et al., MemConflict, 2026 preprint](https://arxiv.org/abs/2605.20926) and [Shao et al., 2026 preprint](https://arxiv.org/abs/2605.07313) | Test conditional validity, competing memories and growth of histories holding evidence fixed. Both expose performance degradation under interference. | Their added records can alter scores, search and agent behavior. The fixed-order comparison conditions separately on survival and the exact price of co-admitted records. |

**Claim boundary.** This search did not locate the exact four-intervention comparison in conversational memory. It follows readily from prior results and a choice of counterfactual grouping. The practical question is whether the measurable penalty predicts reversals across domains and encoders, including under full alternatives and realistic ranking. An IDF computed again after thinning, changed embeddings, a skip-to-fit packer, a fixed total storage cap or overlapping admission groups need separate analysis. Exact prefix probabilities under fixed scores cannot establish that any semantic writer is better.
