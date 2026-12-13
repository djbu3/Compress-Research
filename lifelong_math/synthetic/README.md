# Controlled experiments on complementary evidence

**A fact can be valuable only in combination. That alone does not make two-action lookahead useful.** When the writer was allowed to propose cheap representations of the right pairs, a one-action search often did just as well. When demands crossed the proposed pairs, two-action search could matter. Once the query vocabulary and fact incidence are known, a [pair-value bound](CERTIFICATE.md) can avoid many exact comparisons. This is a proof and controlled test under explicit assumptions. The real-data check is an offline inequality audit only.

[Initial lock](LOCK.md) · [Lookahead follow-up](GATE-LOCK.md) · [Fresh stress lock](STRESS-LOCK.md) · [Natural-layout lock](NATURAL-LOCK.md) · [Execution log](logs/commands.tsv)

## 1. Exactly matched storage and isolated survival

Take N disjoint clusters of equal size b, choose m clusters uniformly without replacement and let p = m/N. Compare with a uniform subset of exactly mb of the Nb records. Assume 0 < m < N. Distinct records sharing a cluster are both present with probability p. For separate clusters the probability is q = m(m−1)/(N(N−1)). For record sampling the joint probability is u = mb(mb−1)/(Nb(Nb−1)). Counting pairs by layout gives

\[
 u = \pi p + (1-\pi) q,\qquad
 \pi = (b-1)/(Nb-1).
\]

Here π is the chance that the second of two distinct uniformly sampled positions shares the first one's cluster. If ρ is the mass of same-cluster pairs in future two-record conjunctions, the gain in complete survival from clustered sampling at *exactly equal count and equal individual marginals* is

\[
 G_{AND}=(\rho-\pi)(p-q).
\]

The gain is positive exactly when ρ exceeds chance. The gain for a two-record disjunction is its negative, since each record still survives with probability p. For an AND/OR mixture, sum the signed differences with the appropriate within-type masses. This uses no learning and is a counting identity. A different price per item, several sufficient routes, or a retrieval mechanism require more work. Equal count is not equal token cost for variable-length text.

For an r-way conjunction touching g distinct clusters, replace the joint probability by \(\binom{m}{g}/\binom{N}{g}\). For multiple sufficient conjunctions, use inclusion–exclusion on their unions. Independent Bernoulli admission instead gives \(p^g\) with random realized size. Its variance in item count is \(Nb^2p(1-p)\), b times the singleton variance. With independent cluster coins separated conjunctions are unaffected, whereas exact capacity creates a penalty. This distinction matters for extrapolating an expected-cost thinning experiment to a strict-cap policy.

[Exact enumeration](exact.py) tried every subset under 300 small designs involving 12 records, 6 pairs, 5 storage levels, 3 partitions, 2 randomness models and 10 layouts. Each enumeration agreed within 1e−10 with the direct calculation. At six retained records the [measured probabilities](results/survival.csv) in percent are

| Two-record demand | Uniform six | Three true pairs | Three shifted pairs | Independent true-pair coins at p = .5 |
|---|---:|---:|---:|---:|
| Local AND | 22.73 | 50.00 | 20.00 | 50.00 |
| Separated AND | 22.73 | 20.00 | 20.00 | 25.00 |
| Local OR | 77.27 | 50.00 | 80.00 | 50.00 |
| Separated OR | 77.27 | 80.00 | 80.00 | 75.00 |

An equal-price shift couples unrelated records and reverses the local AND benefit. The threshold here is 1/11. No semantic model is involved.

## 2. A sequential counterexample

Capacity is two. At the first step A, B and C offer immediate values .5, .3 and .2. At the second, with probability p a new D arrives and the reward becomes one for C AND D. Otherwise the reward is one for A. Only retained records and the arrival can be used. The first-step alternatives AB and AC give expected total values 1.8−p and 1.7. Thus AC wins for p > .1. BC and all smaller subsets are dominated. Enumerating 110 contingent policies at each point on the grid 0 to 1 by .05 confirmed the [switch](results/dynamic.csv), with a tie broken in favor of AB. A myopic optimizer loses .9 at p = 1. This two-stage toy isolates the value of keeping a premise for a possible future combination. Learning the transition law is a separate problem.

## 3. Closed candidate pool with a finite retrieval budget

The [static generator](pool.py) has n facts. Each subject has two time-indexed statements. The n singletons cost two units each. A further n/2 paired representations cost three each plus one operation. An indicated fraction also includes an adjacent third fact at the same price. This is planted truthful redundancy. Costs here are abstract units charged identically at storage and rendering. No real claims use these units. The number of redundant records is rounded to an integer. The budget and record count restrict the set of masks exactly. All available records are genuine alternatives, and duplicate facts count once in either full or delivered coverage.

There are 2n public templates. For each anchor, the local template uses the anchor, its subject's other timestamp, then the same-time statement of the next subject. The other template uses the anchor and same-time statements of the next two subjects. Truncate both to k. One lookup is followed by either a need for all k facts with probability α, or a uniformly selected member with probability 1−α. The latent intent does not modify the search key. This gives the per-query utility

\[
 v_q(R)=\alpha\,\mathbf 1[T_q\subseteq F(R)] + (1-\alpha)|T_q\cap F(R)|/k.
\]

Here F is the union of supplied facts. The ordered prefix R is formed with fixed noisy 32-dimensional cosine keys. Each identity has a Gaussian unit vector and a shared subject vector with coefficient magnitudes √(1−overlap) and √overlap. A record key normalizes the sum of its facts. A template query normalizes the sum of needed vectors with an extra .55 anchor contribution, adds .8 times an independent unit vector, then normalizes again. Ties use the original position. This explicitly models part of what a known key can accomplish and omits generative errors, learning dynamics and uncertain semantic identity.

Demand for a template within its family is proportional to exp(.8z + ε) with observed anchor salience z and latent shock ε, both independent standard normals. The temporal share t mixes the two families. The history draws 24 observations. The actual future demand law mixes that historical source law with an independent shock law at rate d. It is used only to evaluate a frozen decision by integration, except in the labeled oracle. Equal-weight averaging of empirical history and the salience-only distributions is the principal predictor. The cheap ridge alternative learns from 256 separate synthetic histories. It uses an intercept, family, salience, salience-only mass, history frequency, log(1+count), square-root salience mass and the product of log(1+count) with salience mass. Ridge penalty .1 excludes the intercept. Truncate below zero and renormalize. The training law stays nominal even when evaluation factors shift. No LoCoMo labels train the estimator.

The exact algorithm evaluates every feasible mask and maximizes expected utility under the indicated predictor. A greedy step compares true marginal gains per cost for all feasible one-record additions or all additions up to two records, with an option to stop. The latter is **not** exact over the whole pool. Fractional coverage-only greedy maximizes estimated covered fractions in the full state. No pair search is needed for the exhaustive reference solution. [Pilot](results/pilot_means.csv) preceded 64 fresh seeds shared across 21 conditions. The resulting 1,344 instances had 135–1,457 feasible states apiece and 816,832 total. [Raw decisions](results/holdout_outcomes.csv) include 13 methods, 17,472 rows. [Estimation errors](results/holdout_estimation.csv), [timings](results/holdout_timings.csv), [all cell means](results/holdout_means.csv), [paired differences](results/holdout_delta.csv) and per-seed JSON are included.

### Measured results at nominal conditions

The next table distinguishes full complete-set preservation, delivered complete sets, and the expected mixture. All are percentages under the actual synthetic demand. Exact means optimal for the **estimated** weights. The unattainable oracle knows the true synthetic future weights. The closed-pool controls start from the identical candidate options except for atom-only.

| Selector | Full all | Delivered all | Delivered mixture | Mean storage |
|---|---:|---:|---:|---:|
| Fractional greedy | 78.16 | 55.19 | 58.01 | 8.00 |
| One or two moves | 68.23 | 58.37 | 61.14 | 7.84 |
| Exact storage only | 81.99 | 51.01 | 53.94 | 8.00 |
| Exact delivered fractional | 67.65 | 61.03 | 63.67 | 8.77 |
| Exact atom-only | 60.82 | 59.18 | 60.28 | 8.00 |
| Exact delivered, fixed mixture predictor | 67.89 | 63.44 | 65.42 | 8.77 |
| Exact delivered, ridge predictor | 68.30 | 63.36 | 65.41 | 8.77 |
| Exact oracle | 70.45 | 66.62 | 68.35 | 8.75 |

For all intervals, average paired changes across seeds and resample seeds 5,000 times using seed 701. Report equal-tail 95% empirical limits. A common seed controls paired comparisons. Different conditions with the same seed are dependent. The primary preregistered decisions were

| Comparison and condition | Mixture gain in points [interval] | Decision |
|---|---|---|
| Exact complete vs exact fractional, α = 1 | +2.85 [1.46, 4.37] | Passed point gain >2 and lower endpoint >0. At α = 0 they coincide. |
| Two-move vs one, α = 1 | 0 [0, 0] | Failed despite the complementary utility. |
| Exact retrieval vs exact storage, budget 3 | +7.20 [4.61, 10.11] | Passed on delivery. Stored mixture fell by 12.38 [10.49, 14.28]. |
| Ridge vs fixed mixture, default | −0.01 [−0.41, 0.33] | Failed against a simple deterministic competitor. |
| Exact all vs atom-only, default | +5.14 [3.49, 6.83] | Passed. Alternative keys and prices both changed. |

The gain of exact mixture over fractional delivery fell to 0.02 points [−2.60, 2.43] with independent shock replacement. A better objective cannot compensate for inaccurate estimates of latent future demand in general. Under the zero-work ablation atom-only and full-pool optimization matched by construction.

## 4. A prediction from the null result

The 64-seed experiment found a 13.48-point benefit of a second move for low temporal demand, a secondary condition. We froze a new test on seeds 41001–41032. Each has 2 sizes × 2 temporal shares × 3 delivery budgets. The retrieval-aware 2-move selector uses the identical fixed predictor. At cost four two atom records fit, and no second item fits alongside a 3-unit pair. Low t means most requests are cross-subject combinations. The cheap same-subject candidate is unlikely to complete such a request, making two singleton additions valuable. At cost three two atoms cannot co-occur. At six, several items can fit. [Measured interactions](results/gate_effects.csv) in percentage points of delivered mixture, averaging sizes within seed before pairing

| Retrieved budget | Two vs one, t = .25 | Two vs one, t = .75 | Difference of differences |
|---|---:|---:|---:|
| 3 | 0.00 | 0.00 | 0.00 [0.00, 0.00] |
| 4 | 15.28 | 0.00 | 15.28 [12.03, 18.49] |
| 6 | 2.32 | 1.32 | 0.99 [−1.12, 2.85] |

The independent seed check clears the five-point interaction threshold at four. The proof at budget three applies to the first action. Later equality is measured. A wider search helps when it completes useful combinations that are both unrepresented and deliverable. It is not enough that the task is conjunctive. Here demand share, record format and item prices align mechanically by construction. Real-world relevance needs a separate test.

## 5. Avoiding unnecessary pair evaluations

The [certificate](CERTIFICATE.md) bounds two-action value using the two singleton outcomes. Only queries where each candidate could add indispensable positive evidence need a relaxed bound of one. A stricter check requires both to fit the delivered prefix. Because the mean of valid per-query bounds is a valid expected-utility bound, many pairs cannot beat the singleton incumbent. This is safe screening of a fixed two-action comparison using a known estimated demand model. Computational claims assume explicit templates or a provably safe upper relation over them.

In the [384-case comparison](results/gate_summary.csv), exhaustive two-action search checked 146.09 pairs per run, taking 1.357 ms. Using fit and required exclusive facts reduced that to 1.125 pairs and 0.900 ms. Checking exact ranking conditions reduced the count further to 1.070 but took 1.110 ms. The measured full trajectories matched exactly, including ties. One-action search was faster at 0.663 ms. Search time excludes shared input construction, checks, future scoring and validation against fully enumerated subsets. It includes strategy-specific setup and the scores of the candidate singleton actions. Dense masks are used in this first laboratory. The simple exclusive-fact test outperformed the more aggressive rank-aware check in elapsed time.

A second [stress check](results/stress_summary.csv) used 16 untouched seeds × 3 sizes × 2 cost regimes × 2 duplicate regimes. Each case had three timing repetitions in randomized method order. The sparse evaluator sorts only active records, in contrast to the earlier dense implementation. Variable prices include an item costing five with retrieval budget four. Duplicate compressed records share keys and ties preserve source order. At 12 facts the sparse and dense scans agreed. All 192 cases returned exactly the same two-action trajectory under each bound as under the unpruned scan. Independent inequality checks examined 64,850,928 query–pair–bound cases, counting three overlapping bounds. This number is computational volume. Statistical uncertainty is across 16 seed blocks. The pooled mean is weighted by equal numbers of runs at each configuration, so the largest instances drive wall time. The confidence interval for mean time saved uses a paired ratio of resampled means.

| Method | Mean pair evaluations | Mean search ms | Time saved vs scan | Future mixture % |
|---|---:|---:|---:|---:|
| Two-move full scan | 1,632.05 | 47.17 | — | 32.83 |
| Price only | 781.82 | 26.83 | 43.13% | 32.83 |
| Price and exclusive demands | 4.89 | 8.25 | 82.51% [81.60, 83.35] | 32.83 |
| Plus rank test | 4.73 | 11.59 | 75.42% | 32.83 |
| One move | 0 | 4.03 | 91.46% | 27.06 |

At 18, 36 and 60 candidates the exclusive test saved 33.52%, 76.31% and 86.77% of mean scan time. It is a vectorized quadratic screen over candidate pairs and demand templates. Fewer exact pair evaluations do not imply a subquadratic algorithm. The threshold and time results do not cover systems that infer fact incidence with a neural model, rebuild keys after every proposal or have many thousand candidates. Timing ratios represent this machine, concurrent workloads and these NumPy implementations. [All attempts](results/stress_decisions.csv).

## 6. Natural-layout inequality audit

[Code](natural.py) checks the theorem offline, using the prior LoCoMo panel only as an oracle. It does not construct a new memory, choose records for deployment or produce new LoCoMo scores. No policy evaluation uses this oracle screen. We fixed a 32-record resident set by hashing independently of questions. The hypothetical additions were either 32 other positions clustered around the midpoint of source order after excluding residents, or 32 other hash-selected records. The three universes were the previous raw, event and atomic record collections. Each of seven histories used an equal mixture over all its positive questions, immutable cached MiniLM singleton order, and full eligibility, k=5, 128 and 256 retrieval tests. A source line plus newline supplies the fixed additive price. Source positions only identify existing witness groups. A prefilter sets all upper bounds to zero when the full 64-position universe cannot contain any positive route.

[Across 168 scenarios](results/natural/test_scenarios.csv), 83,328 hypothetical pair actions induced 11,915,904 repeated query–pair comparisons. Zero per-query bound violations or strict-gain mismatches. The price condition alone screened 8.39%. Adding positive-group relevance screened 95.14%. Adding ranking feasibility screened 95.17%, with [history bootstrap limits](results/natural/uncertainty.csv) of 85.66% to 99.94% on the same seven histories. Only seven scenarios strictly improved the best singleton density, all raw blocks from histories 48 and 50. Eight scenarios had a zero singleton incumbent. Retaining ties prevented any deletion based on a zero bound there. The 146 occurrences in which both new records were indispensable to positive support after retrieval are repeated checks, not independent requests.

Interpret the high pruning rate cautiously. The sampled universes support relatively few claims, and most candidates are irrelevant to most queries. There were just 28 query–scenario cases exposed to at least one possible incompatible group in these universes. The conservative conflict fallback had the same overall pruning rate. A deliberately constructed counterexample demonstrates the need for the guard even though the naive rule failed zero times in the sample. Comparisons without complete positive support cannot identify whether the real verifier omitted a route. Neither the true query list nor the reference incidence is available for memory maintenance. This audit verifies inequalities in these layouts and does not measure deployment savings.

## Reproduction, limits and cost

The [exact log](logs/commands.tsv) records UTC starts and commands. Scripts use UTC timestamps and per-attempt GNU time logs. The initial pilot report writer raised a duplicate-key error while exporting storage and work. We renamed input columns, repaired the exporter and ran it on the same cached pilot before freezing holdout execution. The failed attempt is in [the log](logs/pilot_summary.log). No outcome threshold was changed. Tests cover exact dynamic solutions, role and time substitution, complete deletion, nonmonotonicity, independent state and prefix replay (2,448 query-state combinations), trap cases and probability normalization.

All programs run locally on one pinned CPU thread. The core synthetic suite used CPython 3.12.14 and NumPy 2.5.5. The natural-layout check used the parent environment and old frozen cached keys. No new model calls, generated tokens or new persistent benchmark indices. Per-attempt measured totals across the logged 15 invocations were 131.19 CPU seconds and 159.56 wall seconds. The largest peak RSS was 164,020 KiB for the natural-layout check. The static holdout cost 15.98 seconds wall and 43,736 KiB peak. The 384-case bound run cost 8.50 seconds and 45,744 KiB peak including independent checks. The larger sparse stress run cost 95.74 seconds and 60,824 KiB peak including checks. Individual search times are separate from generating data and scoring hypotheses. Closed-pool selection times in holdout_outcomes.csv are on a precomputed matrix. Average matrix construction cost was 7.29 ms per instance. All generators and inference in this folder are synthetic except the explicitly marked natural witness oracle.

From this folder run the commands below on Linux. GNU time and taskset are required. Set SYNTH_CORE to an available logical CPU. The parent run launcher takes its own PYTHON_BIN compatible with the earlier study. Regeneration of committed rows will change measured times. Seed-level JSON checkpoints are verified against immutable code hashes and resumed by default. To recompute everything in an empty copy, preserve source, lock and logs files, and start with an empty results directory. The natural stage needs the preceding private discovery directory.

~~~bash
export SYNTH_PYTHON="$HOME/locomo_compaction/.venv/bin/python"
export SYNTH_CORE=1
bash replay.sh
# Optional natural-layout oracle after configuring DISCOVERY and PYTHON_BIN
bash replay.sh natural
~~~

Tests and summaries are deterministic apart from elapsed-time and peak measurements on the pinned Python/NumPy combination. [Static model](pool.py) · [Exact enumeration](exact.py) · [Gate](gate.py) · [Sparse stress](stress.py) · [Audit](audit.py) · [Confidence summaries](summarize.py). The 256 ridge-fit instances, pilot, initial 64 seeds and two subsequent fresh seed ranges are disjoint. The later seed checks are within the same generator family. They provide controlled replication of the specified mechanisms and cannot establish success on open-ended conversations.

## Replay verification

The cached replay regenerated the 17 main and two natural summary CSVs. Eighteen matched the original SHA-256 checksums directly. One table had a largest absolute numerical difference of 6.66 × 10⁻¹⁶. On JSON resume, Python 3.12 sums native floating values differently from the original NumPy scalars. [The replay postprocessor](canonical.py) recomputes the affected three columns from unchanged per-decision values using the original NumPy scalar type. It first enforces numerical agreement better than 10⁻¹². After that normalization, all 19 files matched [the original digests](ORIGINAL.sha256) exactly. This does not affect a threshold, selected action or reported digit. Check with `sha256sum -c --quiet ORIGINAL.sha256` after replaying the included caches. Fresh timed runs need not match timing-dependent digests. Including verification and the scalar normalization, the 25 recorded invocations used 149.09 CPU seconds and 189.12 summed wall seconds.
