# Twenty hypotheses about useful memory under constraints

The [prospective list](design/funnel.tsv) contains 28 screens. The hypotheses below group related screens by the mechanism they test. Their numbering, wording and ratings are **retrospective**. The [protocol](PROTOCOL.md) and study-specific locks contain the original predictions, comparisons and decision thresholds. Follow-ups triggered by surprises are identified separately. A proposal in this register does not establish that an experiment ran.

**Practical gate.** On development histories a challenger needs a gain of at least two percentage points in either full or 256-token complete evidence, a loss of at most one point on the other, competitive behavior across storage limits and justified cost. The [development decision](design/selected.json) retained diverse selection. Extra arms in the retrospective comparison serve as controls. The synthetic study has separate [thresholds](synthetic/LOCK.md). Full retention means one entire sufficient evidence set survives with required qualifications. A record in storage might never enter a small retrieved prefix.

## Ranking

Each score runs from 1 to 5. A higher number favors further work. Novelty is my estimate of distance from the closest known result after the [literature check](LITERATURE.md). Significance concerns potential scientific impact if true. Math concerns the strength of the formal explanation. Testability concerns identification given available controls. Simplicity concerns implementation and assumptions. Feasibility includes deployment cost and access to inputs. Rows are ordered by the unweighted sum, breaking ties by ID. These ordinal judgments organize the research record. Empirical gates determine adoption.

| ID and hypothesis | Screens | Novelty | Significance | Math | Testability | Simplicity | Feasibility | Total |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| H01 Joint survival and competition | 1, 26, 27 | 3 | 5 | 5 | 5 | 4 | 4 | 26 |
| H02 Local coordination | 2, 4 | 2 | 4 | 5 | 5 | 5 | 5 | 26 |
| H04 Complement or substitute | 5, 6 | 2 | 4 | 5 | 5 | 5 | 4 | 25 |
| H08 Reversible marginal costs | 12, 13 | 2 | 3 | 4 | 5 | 5 | 5 | 24 |
| H12 Shrinkage of demand | 17 | 1 | 4 | 4 | 5 | 5 | 5 | 24 |
| H16 Dilution and contextualization | 21, 22 | 3 | 4 | 4 | 5 | 4 | 4 | 24 |
| H05 Irrevocable group priority | 7, 8 | 2 | 4 | 4 | 4 | 4 | 5 | 23 |
| H09 Diversity under pressure | 14 | 1 | 4 | 4 | 5 | 4 | 5 | 23 |
| H10 Price the delivered set | 15 | 3 | 5 | 5 | 5 | 3 | 2 | 23 |
| H17 Exact lexical cues | 23 | 1 | 4 | 3 | 5 | 5 | 5 | 23 |
| H03 Lexical alignment | 3 | 2 | 3 | 3 | 5 | 4 | 5 | 22 |
| H06 Whole-day density | 9 | 1 | 3 | 3 | 5 | 5 | 5 | 22 |
| H07 Local or repeated context | 10, 11 | 2 | 4 | 4 | 5 | 3 | 4 | 22 |
| H15 Future option value | 20 | 2 | 5 | 5 | 5 | 3 | 2 | 22 |
| H18 Compression affinity | 24 | 2 | 3 | 3 | 5 | 4 | 5 | 22 |
| H20 Adaptive expansion | 28 | 1 | 4 | 3 | 5 | 4 | 5 | 22 |
| H11 Robust demand | 16 | 2 | 4 | 5 | 4 | 3 | 3 | 21 |
| H13 Amortized demand | 18 | 1 | 4 | 4 | 5 | 3 | 4 | 21 |
| H14 Competitive proposals | 19 | 2 | 5 | 4 | 3 | 3 | 2 | 19 |
| H19 Predict a rewrite | 25 | 2 | 5 | 3 | 2 | 2 | 2 | 16 |

## Admission and dependence

### H01 · Joint survival and competition

**Claim.** Sharing a decision within a date raises survival of locally necessary evidence, while co-admitted higher-ranked records consume some of that gain before delivery.

A single conjunction over r items in d independent blocks survives with probability $p^d$ compared with $p^r$ at item level. A substitute route can reverse the change. First compare complete Boolean reliability on raw histories at p = ½ against independence and a single shortest route. Reject the storage prediction on a nonpositive effect and the value of route modeling if the discrepancy and reversal checks in the funnel fail. Repeated article supports supply an external structural test. The later [delivery lock](design/delivery.md) tests the competition channel by separating required and other block members. A zero companion penalty where the extras should bind would challenge the explanation.

One coin per block is cheap. Exact retrospective scoring requires a decision diagram and budget distributions. Missing evidence routes, length-dependent admissions and corpus-dependent ranking can break the interpretation. A negative result limits where a storage calculation is actionable. See [Boolean delivery](tables/boolean_summary.csv), [single-set costs](tables/prefix_summary.csv) and [external test](tables/hotpot_summary.csv).

### H02 · Local coordination

**Claim.** Shared decisions for adjacent pairs retain some of the date effect with lower storage variance.

Pairs put less squared cost on a single coin than whole dates. Compare against singleton decisions, whole dates and equal-size shuffled pairs. Require positive survival gain, lower variance than days and an advantage over shuffling. Same-day pairs may cross topics or split a longer exchange. Linear grouping plus eight shuffles suffices. A null advantage would identify cluster size alone as an adequate explanation. Nearest work includes Chen & Yi's two-level sampling and ContextFact's adjacent-turn comparison, reviewed in [sections 1 and 5](LITERATURE.md). See [development survival](tables/dev/survival.csv).

### H03 · Lexical alignment

**Claim.** Pairing words in common within a date can recover dependencies spanning separate exchanges.

If shared vocabulary signals joint demand, matching by content-word overlap should beat adjacency at p = ½. Stop if it fails to improve full survival. Quadratic within-date comparisons suffice. Near-duplicates may instead be substitutes. A loss would disqualify lexical resemblance as an automatic proxy for complementarity. Compare [MemForest](https://arxiv.org/abs/2609.08273) and [SG²RAG](https://arxiv.org/abs/2610.15285), which use richer semantic signals. See [route diagnostics](tables/test/survival_diagnostic.csv).

### H04 · Complement or substitute

**Claim.** Exact-cap pair selection favors AND demands only above chance within-pair concentration, while negative dependence favors two-way OR.

For fixed uniform capacity, selecting one group reduces the probability of another. Count all equal-size subsets for 12 records and compare the identical pair graph with a shifted matching. Reject a wrong sign or analytic discrepancy above the [locked tolerance](synthetic/LOCK.md). A separate two-coin check at p = ½ lets one record survive exclusively. Analytically OR rises from ¾ to 1. Variable prices and overlapping sufficient sets destroy the simple threshold. A failed enumeration would invalidate the implementation before any real-data claim. This uses standard [dependent rounding](https://www.cs.umd.edu/~srin/PDF/2005/depround-dec05.pdf) and [joint reliability importance](https://doi.org/10.1016/S0377-2217(01)00306-X). See [fixed-count results](synthetic/results/survival.csv).

### H05 · Irrevocable group priority

**Claim.** A shared lifetime priority can translate the expected-storage gain to chronological hard caps.

Use reproducible hashes and replay 12 seeds at four storage limits. Compare full raw evidence against singleton priority at 3,000 and check retrieval, acquisition and retained old evidence. Whole groups may leave unusable slack or be too big to enter. Smaller pairs could mitigate this. The [online lock](design/admission.md) restricts pairs to the expected-cost diagnostic unless boundaries are fully paid. Sorting priorities is cheap. No persistent group labels may be reconstructed from discarded history. A failed translation would separate reservoir behavior from independent Bernoulli calculations. See [chronological outcomes](tables/transfer_pred.csv). Compare [Vitter](https://www.cs.emory.edu/~cheung/Courses/584/Syllabus/papers/RandomSampling/1985-Vitter-Random-sampling-with-reservior.pdf), [priority sampling](https://arxiv.org/abs/cs/0509026) and [EMBER](https://arxiv.org/abs/2606.05894).

## Valuation, representation and optimization

### H06 · Whole-day density

**Claim.** Valuing a whole date by summed salience per fully serialized token protects the context of high-value events.

Compare a sorted list of date bundles with individual density. Require the practical gate. One pass for benefit and header cost plus sorting suffices. An expensive outlier day can exclude itself and many unrelated useful records. Failure identifies the cost of indivisibility. Closest work is [MemForest](https://arxiv.org/abs/2609.08273) and [MemPrice](https://arxiv.org/abs/2610.24955). See [development comparison](tables/dev/summary.csv).

### H07 · Local or repeated context

**Claim.** Neighbor credit should recover premises undervalued in isolation, while repeated concepts can indicate cross-date demand.

Try local score propagation in one pass and cross-date content overlap with quadratic comparisons. Compare each to density under the development gate. A further [locked intervention](design/admission.md) assigns an adjacent edge a bonus that can change sign with overlap. Compare exact linear, unsigned, signed and shuffled-edge objectives with the same date charges. The path dynamic program costs order n times cap for n records. Deletion can create false neighbors. Recurrence can mean repetition rather than future need. Losing to the shuffled or linear objective would narrow the problem to the usefulness of the interaction weights. Compare [SG²RAG](https://arxiv.org/abs/2610.15285), [ContextFact](https://arxiv.org/abs/2611.29155) and [MemForest](https://arxiv.org/abs/2609.08273).

### H08 · Reversible marginal costs

**Claim.** Factoring recurring leading subjects can save storage and change which records fit without rewriting their content.

Require exact order and text reconstruction. Compare against date-only packing, reject a failed round trip or savings below 1%, then apply the practical gate to insertion with exact local cost changes. Encoding is linear in text. Ordered insertions can take quadratic work with an array. Varied subjects and tokenization can eliminate gains. A negative result bounds the remaining benefit available from this specific structural redundancy. Compare [CMV](https://arxiv.org/abs/2602.22402), [Zstandard](https://www.rfc-editor.org/info/rfc8878/) and [SimpleMem](https://arxiv.org/abs/2601.02553). See [codec implementation](src/admit.py).

### H09 · Diversity under pressure

**Claim.** Discounting repeated features can preserve a broader range of answer-bearing records at medium caps.

Diminishing credit for already represented content should outperform standalone density if independent needs dominate. Compare with density across development caps and require the practical gate for a replacement. Updating feature counts is cheap relative to rewriting. A repeated term can name different dates or relations. Failure would expose the weakness of treating feature coverage as evidence coverage. Compare [LMVU](https://arxiv.org/abs/2610.29234) and [QESChunker](https://arxiv.org/abs/2610.36557). The archived diverse heuristic is a comparator. Its presence does not prove a submodular approximation ratio for this metric.

### H10 · Price the delivered set

**Claim.** Selecting records according to the estimated utility of the entire retrieved combination can outperform both fractional return and storage-only optimization.

For each candidate subset, simulate the same strict prefix under allowed synthetic templates. Compare to exact fractional utility, exact full storage utility, coverage and one- vs two-action greedy. Use the [predefined gains and paired intervals](synthetic/LOCK.md). Exact search grows exponentially. A pair scan is quadratic per step before evaluating queries. The [follow-up certificate](synthetic/CERTIFICATE.md) uses exclusivity and fit to skip pairs safely under its assumptions. Wrong demand estimates, unverified incidence or an already available cheap bundle can eliminate the advantage. A null result identifies when search width or verification is wasted. See [controlled decisions](synthetic/README.md) and [pruning antecedents](papers/PAIR-PRUNING.md).


## Demand, generation and sequential value

### H11 · Robust demand

**Claim.** Protecting against shifts of probability mass between plausible future demands may improve worst-case utility over nominal selection.

For each feasible mask, shift up to a prescribed total variation radius from high to low utility templates. Compare the policy to nominal optimization under a separately chosen shifted evaluation law. Sorting utilities costs order Q log Q per state for Q templates. For the specified ambiguity set an exact robust optimum cannot be worse than nominal selection on its own criterion. Require positive paired lower endpoints on both worst-case and shifted evaluation utility to warrant adoption. Ties provide no incentive to pay for robustness. An overly pessimistic radius can overprotect irrelevant demands. The negative result would clarify the cost of misspecification. [Agrawal et al.](https://arxiv.org/abs/0902.1792) vary dependence at fixed marginals, a different ambiguity set. The [separate robustness test](synthetic/TV.md) controls the ambiguity radius independently of drift. At radius .25 the [robust choice](synthetic/results/tv.csv) changed only one of 64 nominal history-only decisions. Worst-case gain was +0.029 percentage points with a paired lower endpoint of zero. That fails the gate. For binary utility with an unavoidable failed template, the robust objective is simply nominal success minus the radius, floored at zero.

### H12 · Shrinkage of demand

**Claim.** Mixing frequencies with a public salience prior improves decisions for sparse histories.

Sampling error in 24 historical draws can hide low-frequency templates. Compare equal mixing against frequencies alone using identical exact selection and future evaluation. A nonpositive utility difference falsifies the prediction. Linear arithmetic per template suffices. A biased prior or ample history should erase the benefit. A negative outcome would argue against more elaborate unsupervised salience. [Nominal synthetic utility](synthetic/results/holdout_means.csv) was 65.42% with mixing versus 63.77% on counts alone. Compare [WhenLoss](https://arxiv.org/abs/2605.24579), which forecasts questions with a writer. See [estimation diagnostics](synthetic/results/holdout_estimation.csv).

### H13 · Amortized demand

**Claim.** A learned correction for sampling noise can improve future utility enough to justify training.

Fit a small ridge model on independent synthetic instances and reuse its estimates in the same optimizer. Beat each of uniform, prior, counts and fixed mixing by the [registered margin](synthetic/LOCK.md) before considering a neural learner. This requires 256 training instances and a cheap linear prediction per template. Shifted demand or near-identical induced rankings can erase any utility gain. A negative result favors deterministic estimation. The test learns weights, leaving optimization explicit. Compare [Wan & Liu](https://arxiv.org/abs/2606.19587) and [LMVU](https://arxiv.org/abs/2610.29234). See [held-out differences](synthetic/results/holdout_delta.csv).

### H14 · Competitive proposals

**Claim.** A second targeted generation stage is worth its cost only where novel accepted bundles create valuable choices.

Inspect the earlier accepted matrices, compare greedy and exact selection on each and inspect paired revisions. Stop before new inference if the cached test shows insufficient opportunity. A future positive test would pay for one joint generation plus at most one focused stage and bounded verification. Dominated candidates or a faulty verifier can eliminate useful competition. Failure directs effort toward representation and validation. [OAS](https://arxiv.org/abs/2607.17545) compares operator utilities and [MEMOIR](https://arxiv.org/abs/2611.07631) gates merges. The private discovery archive’s `research/POOLS.md` recorded zero covered-row or token advantage from exact selection on 355 accepted matrices. That is a local operational metric.

### H15 · Future option value

**Claim.** A low-value premise today can justify displacing a higher-value fact if tomorrow's arrival would complete a valuable combination.

Enumerate two-stage contingent policies and compare expected return against myopic admission. Reject the mechanism in this toy if the actions always tie in value. The small state table is cheap but grows exponentially with capacity and horizon. Unknown transition laws or uncorrelated future demand limit its use. A null would favor recency heuristics. [MemPrice](https://arxiv.org/abs/2610.24955) provides the relevant distinction between irreversible trajectories and same-state comparisons. The [toy](synthetic/results/dynamic.csv) isolates option value. It does not estimate a useful real-world age coefficient.

## Neural and retrieval mechanisms

### H16 · Dilution and contextualization

**Claim.** An unrelated companion lowers the competitive rank of a target more than a useful one, and contextual encoding can recover part of the loss.

Normalized addition dilutes a highly aligned target when the companion contributes little query projection. Replace just one key in an otherwise unchanged score vector, testing centroid and actual joint encodings. Reject universal dilution if a model shows little score or rank loss. Reject general contextual recovery if its change versus the centroid is nonpositive with useful companions. Reuse two cached encoders, then run the [small matched swap and pooling check](design/geometry.md). Resolution of references, anisotropy or rank margins can change the sign. A negative result would discourage using cosine alone for consolidation. See [two-encoder results](tables/test/geometry_summary.csv) and [pooling probe](tables/test/cpu_summary.csv).

### H17 · Exact lexical cues

**Claim.** A lexical channel can recover evidence with distinctive temporal or numerical anchors missed by pooled keys.

First compare cached hybrid versus dense retrieval at 256 tokens on the date and number strata. Require positive effects on both per arm. Run-time postings and any retained lexical dictionary must be charged. Paraphrases, aliases and context-relative dates can defeat matching. Failure would rule out blanket use of exact-token exceptions. [Luo et al.](https://arxiv.org/abs/2610.13277) instead match contextual token states. The [screen](screens/PLAN.md) uses a broader hybrid as a proxy. [Changes by stratum](screens/retrieval.csv) cannot establish that a slot-specific router would win.

### H18 · Compression affinity

**Claim.** Embedding cosine may predict incremental savings from joining two records after controlling for length and word overlap.

Use cached same-day pairs, two development histories and ordinary least squares. Require lower comparison-history mean squared error when adding cosine for repeated-prefix or joint DEFLATE savings. Check the exact initial-word indicator. This costs two dot products and deterministic encodings per pair. Semantic similarity can coexist with different strings, and zero target variance leaves no signal. A negative result favors direct cost measurement. Compare [MemForest](https://arxiv.org/abs/2609.08273) and [CMV](https://arxiv.org/abs/2602.22402). [Prediction errors](screens/prediction.csv) concern reversible redundancy only.

### H19 · Predict a rewrite

**Claim.** A latent forecast could avoid generating an unhelpful rewrite if it predicts net preservation and savings beyond direct estimates.

First require paired outcomes of competing actions on identical inputs, then compare latent prediction against a direct cost-and-coverage predictor at matched skipped-call rates. Stop for missing counterfactuals or no positive signal. Training would require sampled generations, independent evidence checks and a small predictor. Similar embeddings can hide date or speaker errors. A negative finding prevents paying to learn a weak proxy. [OAS](https://arxiv.org/abs/2607.17545) already predicts action utilities before generation. The available proposal audit and H18 are preliminary checks. A learned latent rewrite gate remains unvalidated.

### H20 · Adaptive expansion

**Claim.** Delivering a neighboring passage only when enough context remains can preserve local premises while making room for distant ones.

Compare fixed delivery and conditional half-budget expansion under unchanged pair scores. A lack of consistent improvement across exposed corpora rejects a general rule. Cost is linear in the inspected list. A short but vital neighbor may lose out under the threshold. A null identifies the weakness of length as a proxy for complementarity. [SCAR](https://arxiv.org/abs/2606.16661) and [D-ACR](https://arxiv.org/abs/2612.01976) use semantic expansion or contiguous spans. See the private discovery archive's `RESULTS.md` and `tables/half/summary.csv`.

**Later exploratory intervention.** The [date-interleaving lock](design/order.md) adds a 29th screen after the initial effects. Moving each date's first hit forward can protect leading witnesses, while penalizing later ones. Compare unchanged order and interleaving at p = ½ and 1 on both memory benchmarks. This tests the H01 competition explanation using a feasible read operation. It was outside the initial 28 and receives no retrospective promotion. See the [LoCoMo contrasts](tables/interleave.csv).

## Three closest comparisons per main direction

**Joint survival and delivery.** [Chen & Yi](https://www.cse.ust.hk/~yike/sigmod17.pdf#page=3) already show the same matching-key survival multiplier for sampled joins. We ask whether an observable date or adjacency approximates an unknown key. [Li, Saha & Deshpande](https://people.iiis.tsinghua.edu.cn/~jianli/paper/vldbj-ranking-final.pdf#page=10) already supply the correlated ranking polynomial. The [additional comparison](papers/PREFIX.md) splits changes in background cost, necessary decisions and compulsory companions. [EMBER](https://arxiv.org/abs/2606.05894) already tests query-blind evidence retention, but its fractional gold-turn metric can be invariant to our intervention.

**Pricing and selection.** [MemPrice](https://arxiv.org/abs/2610.24955) adaptively prices active context over time. Here H07 pays exact current serialization costs and H10 simulates which evidence actually fits after ranking. [QESChunker](https://arxiv.org/abs/2610.36557) optimizes contiguous boundaries with supervision from fitting questions. Real-data priorities here use only incoming and stored content. [Feldman & Izsak](https://arxiv.org/abs/1407.6328) already analyze bundles under bounded complementarity for monotone objectives. A prefix can eject useful items. Our pruning check preserves the chosen two-action scan under stated assumptions without establishing a global approximation ratio.

**Geometry.** [Wu et al.](https://arxiv.org/abs/2604.11628) already identify sparsity and aggregation damage. H16 fixes distractors and changes only the target representation. [Conti et al.](https://aclanthology.org/2025.emnlp-main.1150/) train contextual embeddings. This experiment changes pooling support without retraining. [ContextFact](https://arxiv.org/abs/2611.29155) already finds adjacent-turn benefits under matched unique-turn budgets. Here an isolated edit holds the number of competing keys fixed and distinguishes normalized addition from encoding both texts. None of these probes alone demonstrates semantic preservation.

The [literature review](LITERATURE.md), [controlled results](synthetic/README.md) and [online selection decision](design/selected.json) give the evidence behind these priorities. In particular, a positive synthetic mechanism does not establish that the inputs required to deploy it can be obtained cheaply and reliably.

## Evidence disposition

This index distinguishes tested components from proposed extensions. Changes are percentage points unless otherwise indicated. The input assumptions above restrict what each result can support.

| Hypotheses | Measured decision or remaining limitation |
|---|---|
| H01 | Mechanism retained. On [LoCoMo raw MiniLM](tables/boolean_summary.csv) date grouping gave +6.50 full, −0.65 at one record and +1.20 at 256 tokens. On [HotpotQA](tables/hotpot_summary.csv), +4.67 full became +0.18 at 256. These are expected changes at p = ½. The latter uses annotated supports. |
| H02–H04 | In [raw development histories](tables/dev/survival.csv) at p = ½, adjacent pairs gained 0.52 over independence. Shuffled pairs lost 0.02 and lexical pairs lost 0.51. Adjacency had lower storage dispersion than entire dates. [Fixed-count enumeration](synthetic/README.md) confirms opposite effects on local AND and OR. No semantic detector identifying complements before admission follows from that result. |
| H05 | [Raw 3,000-token storage](tables/transfer_pred.csv) averaged 15.18% full for date priority versus 10.58% for item priority. The event gain of 5.17 points was larger than raw's 4.60, contrary to the expected ordering at this cap. No strict-cap paired-priority claim. |
| H06–H09 | [No new challenger passed development](design/selected.json). Keep the existing diverse control. Round-trip correctness of an encoding alone cannot meet the adoption gate. |
| H10–H13 | [Synthetic results](synthetic/README.md) favor pricing retrieval in the planted task but reveal a loss of full retention. Two-move search tied one move in the main complementarity test. Its later advantage depended on template layout and available room. The robust test and ridge failed their respective gates. |
| H14–H15 | Use the earlier pool audit to avoid another generation cycle. The [two-stage toy](synthetic/results/dynamic.csv) changes first action above arrival probability .1. Estimating that probability for real users remains open. |
| H16 | [Encoder effects differ](tables/test/geometry_summary.csv). With raw companions outside the documented support, centroid reciprocal rank changed by −0.131 for MiniLM and −0.039 for E5. Contextual encoding reduced the MiniLM loss to −0.062 but enlarged E5's loss to −0.071. Reject a universal contextual rescue. |
| H17–H19 | [Lexical and compression screens](screens/README.md) give representation-dependent gains for hybrid retrieval and little reason to add inference for reversible costs. Slot-specific routing, a neural rewrite gate and additional generative runs were not evaluated by these screens. |
| H20 | The archive's conditional expansion failed consistency. [Interleaving at full exposure](tables/interleave.csv) raised 256-token raw MiniLM delivery for leading witnesses by 3.14 points while losing 9.95 points overall. Reject it as a default ordering in this setting. |

