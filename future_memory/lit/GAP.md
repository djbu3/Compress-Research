# Irreversible deletion and the cost of the next witness

**Assessment.** The [prefix-minimization example](../analysis/witness/README.md) is correct. The first row stays necessary until all specialists have arrived because of the missing zeros in the first half. At that point every specialist has a private value in the second half. Mapping every 2 to 1 there even gives a binary example. Keeping the first row in reserve fixes this stream at a cost of one extra row. The example alone says little about policies allowed to keep reserves.

The closest precedent is [Chakrabarti and Wirth, *Incidence Geometries and the Pass Complexity of Semi-Streaming Set Cover*, §§2.1 and 3](https://eccc.weizmann.ac.il/report/2015/113/download/). They already use affine lines followed by a complement, derive a one-pass square-root gap via INDEX and give a threshold algorithm with backup witnesses. Their resource is working space in bits. Below the candidate rows are themselves the charged state, both binary values matter, and the latest row is mandatory. Treat the following as an adaptation. A priority claim for the geometry, threshold principle or square-root phenomenon would be misleading.

## A lower bound even with reserves

For a history of d-column binary rows require the set of values seen in each column and the current row. At every time t the distinct retained rows Bₜ must include the arrival rₜ and satisfy Bₜ ⊆ Bₜ₋₁ ∪ {rₜ}. Let Mₜ be the minimum cardinality of a feasible subset of the whole prefix. Compare |Bₜ|/Mₜ, or its expectation for a randomized policy that is always correct. The worst case ranges over fixed streams and checkpoints. Prefix decisions cannot depend on the suffix. Temporary computation is unrestricted. A dropped row can return only by arriving again.

Let q be a prime power and n = d = q². Index columns by points of the finite plane over F_q. Stream the n indicator rows of the lines y = ax + b, in a fixed order. Then append the bitwise complement of one line L. Consider two checkpoints, immediately before and after the append.

* **Before.** Any one slope gives q disjoint lines partitioning the plane. Their rows provide both a 1 and q−1 zeros at every point. The slope of the latest row includes it. Each row supplies just q ones, so M = q.
* **After.** The pair L and its complement proves M = 2. If L was dropped, the new row supplies no ones on L. Each other old line meets L in at most one point. At least q old rows plus the current row are necessary. When q = 2 the complement can coincide with an earlier row. It contributes none of the q required ones and counts once.

A deterministic policy either keeps all n rows at the first checkpoint, paying ratio q, or misses some L, giving ratio at least (q+1)/2 at the second. The latter is the **exact minimax ratio for these two checkpoints**. Keeping just the latest slope class before the append and adding the arrival suffices. The policy can retain everything earlier because these two checkpoints alone are scored.

For private randomness and an oblivious adversary let b be the expected retained count at the first checkpoint. Among the n−1 nonlatest lines some fixed L is missing with probability at least (n−b)/(n−1). No observation of the random choices is needed. The worst expected ratio is at least

    max { b/q, 1 + (q−1)(n−b)/(2(n−1)) } ≥ R = (q²+2q+2)/(3q+2).

The minimum occurs where the two terms agree. This too is exact for the two checkpoints. Mix keeping everything with keeping a uniformly random slope class plus the current row. The latter has expected size q+1−1/q and gives each nonlatest line inclusion probability 1/q. Choose the mixture with mean qR, which lies between q+1−1/q and n for q ≥ 2. Retain the exact pair on a hit. On a miss retain the chosen class and the arrival. Each nonlatest line has the same miss probability, and the latest is never missed.

The **lower bounds** carry over when every prefix counts, even at a known horizon of n+1. Earlier costs prevent inferring the same exact constants for that larger game. Taking the largest power of two q ≤ √d and padding with constant columns gives an Ω(√d) lower bound for general d ≥ 4. For fixed-width compact JSON of equal-size rows the cost is 1+c|Bₜ| for constant per-row charge c within an instance. The asymptotic gap survives. The exact ratios above count rows.

## A matching order of growth

Adapt the one-pass threshold rule from [Algorithm 2 of Chakrabarti and Wirth](https://eccc.weizmann.ac.il/report/2015/113/download/). Mark a row permanently when it adds at least τ = ⌈√d⌉ column-value pairs outside the union of previously marked rows. From the previous output plus the arrival keep all marked rows, current, and one witness per pair still uncovered. Drop the rest. This preserves the entire unary signature by induction.

At any prefix with optimum M there are at most dM distinct pairs, so at most dM/τ threshold admissions. Every row outside the marked family covers at most τ−1 pairs outside its union, since that union only grows. Applying this to an optimal cover bounds the residual by (τ−1)M. The total is at most (d/τ+τ−1)M+1 rows with one membership bit per row. This proof also permits nonbinary columns.

For a strict array with latest last and no external flags, order can encode the marks. For s ≥ 6 rows, use the lexicographic permutation rank of the first s−1 rows to store the membership mask on all s sorted rows, since (s−1)! ≥ 2ˢ. For s ≤ 5 mark every retained row. At most five extra admissions can occur over the whole run because marks are permanent. The bound becomes **(d/τ+τ−1)M+6**, giving Θ(√d) worst-case competitive order together with the lower bound. This construction uses the freedom to order older rows. A format fixing that order would need another way to represent the marks.

## Scope and verification

[Hu and Sintos](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ICDT.2024.24) preserve a conjunctive query on a subdatabase. [Covering-array generation](https://arxiv.org/abs/1712.07081) can design new rows, and [array reduction](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=918562) starts with an existing test array. [Representative families](https://sites.cs.ucsb.edu/~daniello/papers/efficientRepSetJ.pdf#page=10) preserve feasibility of extensions under matroid independence. [Deletion-robust coresets](https://arxiv.org/abs/2203.01241) address external deletions and approximate maximization. [Dynamic set cover with recourse](https://users.cs.duke.edu/~debmalya/papers/stoc17-setcover.pdf) changes active elements and limits solution changes. None of these distinctions establishes independent novelty.

Run `python3 -B check_gap.py` here. The [audit](check_gap.py) enumerates every feasible subset at the first checkpoint and every possible complement for q = 2, 3, 4. A subset minimum transform finds the cheapest legal successor with both binary values covered. [Results](gap_checks.txt) give 20, 1,224 and 282,864 transitions respectively. The audit checks the randomized mixture and lower bound with fractions, tests the flag encoding and exercises the threshold update on short streams. These are finite checks, with the general argument above.

For unary answers alone the per-column value sets and latest row suffice. Actual old rows may be unnecessary. The upper bound counts rows and need not hold for unequal costs. The lower bound says nothing about arbitrary compressed codes, natural conversation frequency or retrieval of historical conjunctions.
