# Synthetic reservation before scoring

The synthetic laboratory is independent of the real benchmark and has no neural inference. Its unit is one random generator instance. This file is frozen before producing scores. The purpose is to isolate mechanisms and expose limits, not to estimate conversational performance.

## A. Co-retention with exactly matched resources

Take 12 unit records, six disjoint local pairs, and storage for 2, 4, 6, 8 or 10 records. Compare uniform fixed-count records, fixed-count whole local pairs and a shifted perfect matching that breaks all true pairs. Enumerate every subset or admissible grouping. Vary required-set size 1, 2, 3, 4, and local-pair versus separate-pair layouts. Include alternative singletons (OR), simultaneous (AND), and two disjoint sufficient pairs. Retrieve via a perfect router with sufficient capacity to isolate storage. Predict a strict gain for a same-pair AND, strict loss for an OR, strict loss for a separated 2-way AND under fixed capacity whenever possible, and identical single-fact rates. Reject any implementation with an analytic discrepancy over 1e-10. Contrast Bernoulli groups at equal expected, not realized, storage. This is independent of any learned method.

## B. Static closed pools

There are n facts in episodes of two time-indexed facts per subject. A public demand schema makes one same-subject temporal template and one cross-subject template per anchor. Each template names k distinct facts. Each request asks either for all its facts with probability a or for a uniformly random member otherwise. Use the same noisy retrieval key for either request, i.e. a common lookup followed by a read. This isolates complementarity holding the ranking and required-set graph fixed. The writer knows the *space* of synthetic templates, public salience covariates and historical frequencies (24 draws). It knows no realized future requests or weights. The evaluation integrates over a separate shifted demand law. An explicitly marked future oracle only bounds regret. The experiment does not assume access to these templates is feasible on real data.

Candidate singleton records cost two storage/retrieval units and no consolidation. Every subject has a faithful paired record costing three units and one consolidation operation. Potential alternative representations may overlap. Vary extra truthful redundancy as the fraction of paired records that additionally preserve a third fact for the same price. Include no free links or fallback. Lookup ranks only present records by cosine under fixed deterministic noisy synthetic embeddings. Rank once per state, take whole prefix through the first overflow. Measure full and returned complete, fractional, mixture utility and cost separately. The exact solver enumerates feasible subsets rather than assuming monotonicity. Equal-score exact solutions prefer smaller storage then less work then smaller mask. Utility numbers are probabilities under this toy law. The nominal model is a stress test, not an LLM performance model.

| Input | Default | One-at-a-time alternatives |
|---|---:|---|
| Facts n | 8 | 6, 10 |
| Redundancy | 0.5 | 0, 1 |
| Topic overlap | 0.45 | 0, 0.9 |
| Set size k | 2 | 1, 3 |
| All-or-single mixture a | 0.85 | 0, 1 |
| Temporal demand share t | 0.75 | 0.25, 1 |
| Drift mixture d | 0.25 | 0, 1 |
| Storage | 9 | 6, 12 |
| Retrieval | 4 | 3, 6 |
| Consolidations allowed | 2 | 0, 4 |

Seeds 10000–10255 train a ridge predictor of future template weights from public and historical features only. Fixed matched deterministic comparators are uniform, public salience, historical frequencies, and equal mixing of history and salience. No learned model selection. Seed 17 and seeds 201–208 are debug and pilot. Confirm on fresh seeds 31001–31064 without retuning. Factor pairs reuse seeds. Report paired instance means and equal-tail 95% paired bootstrap intervals, 5,000 draws and seed 701. Treat secondary comparisons as exploratory. Timing includes offline construction of feasible sets and utilities separately from selection. Do not interpret selection time on a precomputed matrix as online inference time.

Use equal history–salience weights for primary controls. Methods include a singleton-only fractional greedy selector, all-candidate fractional greedy, 1-move and up-to-2-move retrieval-aware marginal gain per cost, exhaustive storage-only joint, exhaustive return-aware fractional, and exhaustive return-aware mixture selection. Also optimize the latter under the other demand estimators. Predictions and rejection rules follow.

1. Exploiting interactions should improve over return-aware fractional selection when a = 1. Keep as a useful mechanism if mean future mixture gain exceeds 0.02 and the paired interval excludes zero. At a = 0 they must agree exactly.
2. The 2-move greedy selector should beat 1-move if individually subthreshold records complete a set. Keep the costlier search as a contender only for a gain over 0.02 with positive lower endpoint at a = 1. Report exact-selection regret too.
3. Pricing retrieval should improve joint utility relative to storage-only optimization, especially at retrieval budget 3. Require a gain over 0.02 with positive lower endpoint at budget 3 and report the change in full storage utility.
4. Learned demand must beat all four deterministic demand comparators by at least 0.02 each with positive lower endpoints at nominal inputs to justify a more expensive predictor. Compare drift extremes. Test simple public features and fixed mixing before interpreting training.
5. Atomic-only versus full-pool exact search probes representation choice. Require nominal gain over 0.02 with positive lower endpoint. An apparent improvement bundles cost and key geometry. The consolidation-budget ablation isolates availability.

## C. Irreversible update

Two-stage toy with storage two. Present facts A and B compete with arrival C. A future fact D may combine with C. Enumerate every possible first and second state subject to irrevocable discard. Compare a one-step greedy optimum with a finite-horizon optimum for a fixed known transition law. Predict a discontinuous switch when expected future gain exceeds current sacrifice. Verify using independent brute force on an exact probability grid. No tuning on outcomes.

## Costs and boundaries

Use CPython 3.12, NumPy, one pinned CPU thread, <1 GiB virtual memory, no network, GPU or model calls. Allow at most 20 CPU minutes total. Save intermediate rows by seed, aggregate from frozen rows and record elapsed work and peak process RSS. Report aborted attempts and any deviations explicitly. The holdout remains unopened until synthetic counterexamples, feasibility and sanity checks and the pilot are complete.
