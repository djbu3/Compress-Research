# Screen 16. Total variation and complete retrieval

This extension uses the [original closed pool](LOCK.md) and the [separate reservation](TV-LOCK.md). Run `bash run.sh tv tv.py` from the synthetic folder. Verify immutable inputs with `sha256sum -c TV-FROZEN.sha256`. This invocation is additional to the earlier replay totals. It used 1.34 s wall, 1.21 s user, 0.12 s system and 44,332 KiB peak RSS, including tests. See [all 1,152 rows](results/tv_trials.csv) and the [summary](results/tv.csv).

## What robustness can change

For any feasible memory, fix its response vector v over the finite template universe. The worst-case expected utility is the minimum of q·v over probability vectors q with half the L1 distance from nominal p at most r. Transfer up to r probability from the most rewarded templates to a minimizer of v. Each unit of transferred mass loses at most its origin value minus the minimum. Choosing the largest origins first achieves that bound, with transfer stopped when all remaining probability earns the minimum. This proves the finite, unrestricted result even when a minimizing template has zero nominal probability. The implementation sorts and sums lost value. It verifies radius 0 and 1 for every row.

For a deterministic binary reward with at least one failing template, this becomes max(0, p·v − r). A uniformly successful memory is the exceptional case with robust utility 1. When every memory has some failure, the robust transformation is nondecreasing across memories. A nominal optimum is always robust optimal. The reverse fails on a flat segment. Breaking robust ties by nominal score, then the old cost and mask order, guarantees identical selection. The implementation checks that every feasible response has a failure before testing this identity. No new general theorem is claimed.

For nonbinary rewards, compare responses (1,0,0) and (0.5,0.5,0.5) under p = (0.6,0.2,0.2). At radius 0.25 their nominal order reverses, giving worst-case values 0.35 and 0.50 respectively. This planted test is included. The binary argument need not carry over to stochastic lookup integrated within a template, moment constraints, restricted destination supports or structured local shift.

## Observations

Each comparison uses the same frozen candidate pool and historical template estimate. Future demand only scores selections. The primary estimate is the empirical distribution from 24 draws with radius 0.25. Numbers below are robust minus nominal exact selection. Paired intervals use the 64 fresh seeds 81001 through 81064 and 5,000 bootstrap draws at seed 701.

| Reward | Changed selections | Worst-case gain | Shifted-law gain |
|---|---:|---:|---:|
| Complete | 0 | 0 | 0 |
| Mixture with 85% complete | 1 | 0.000293 [0, 0.000879] | 0.000029 [0, 0.000086] |
| Fractional | 34 | 0.03646 [0.02637, 0.04688] | −0.01468 [−0.02612, −0.00396] |

The nominal mixture misses the positive lower-bound gate. For binary response, all 384 comparisons across three radii and two estimates recovered the identical nominal decision. For fractional utility, the worst-case improvement coexists with lower expected utility under the generator's actual shift. The adversary used here can transfer mass to arbitrarily unlikely templates. Its validity as a local model of conversational change has yet to be established.
