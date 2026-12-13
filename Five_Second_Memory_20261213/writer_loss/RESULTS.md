# What survived and what could be retrieved

The 45 configurations use 202 updates across seven previously examined LoCoMo histories and 1,001 positive demands. Each history gets equal weight. Percentages refer to complete required evidence except for the fractional and conflict columns. Names ending in 25, 50 or 85 denote a per-session allowance relative to the event draft, with unused space allowed. Storage grows without a global cap. The two all-repair variants buy every positive verifier decision. See [definitions](EXPERIMENTS.md) for the controls.

## Main comparison

The first three delivery columns report complete evidence in the first 128, 256 and 512 tokens of the pair ranking. The last column uses the independently evaluated singleton E5-small-v2 retriever. The embedding model E5 is unrelated to the adaptive policy E5. Comparison to the earlier 51.76 and 60.28 event and atomic results would mix different retrieval configurations.

| Policy | Tokens | Full | 128 | 256 | 512 | Dense 256 |
|:--|--:|--:|--:|--:|--:|--:|
| E0 | 5,711 | 64.98 | 44.16 | 47.28 | 49.36 | 49.12 |
| E1-50 | 8,444 | 67.72 | 44.81 | 47.64 | 50.38 | 50.20 |
| E2-50 | 8,169 | 66.98 | 44.12 | 46.50 | 48.00 | 49.01 |
| E3-50 | 8,429 | 66.23 | 43.84 | 46.10 | 47.60 | 48.99 |
| E4-50 | 8,443 | 65.82 | 43.98 | 46.19 | 47.71 | 48.85 |
| E5R-50 | 8,438 | 65.73 | 44.00 | 46.22 | 47.73 | 48.77 |
| E5-50 | 8,441 | 65.73 | 44.00 | 46.22 | 47.73 | 48.77 |
| Graph-50 | 8,422 | 69.18 | 46.01 | 49.03 | 51.64 | 51.33 |
| Pre-50 | 8,426 | 66.55 | 44.09 | 46.57 | 47.87 | 49.18 |
| shuffle-50 | 8,392 | 67.90 | 45.02 | 47.79 | 49.11 | 49.87 |
| short-50 | 8,243 | 65.65 | 43.97 | 46.01 | 47.17 | 48.60 |
| novel-50 | 8,443 | 67.98 | 45.19 | 47.77 | 49.29 | 50.67 |
| Long-50 | 8,482 | 70.16 | 45.80 | 49.63 | 52.86 | 52.07 |
| Mass-50 | 8,447 | 69.76 | 46.01 | 49.90 | 52.65 | 51.31 |
| MassRisk-50 | 8,455 | 68.71 | 45.64 | 49.00 | 51.35 | 50.45 |
| Unpriced-50 | 8,450 | 66.77 | 44.13 | 46.99 | 48.80 | 49.60 |
| E2A-50 | 8,427 | 70.25 | 45.51 | 48.89 | 50.82 | 51.41 |
| E3A-50 | 8,454 | 69.07 | 45.21 | 48.97 | 50.87 | 50.71 |
| AtomExtra-50 | 8,494 | 68.67 | 46.12 | 48.37 | 50.09 | 50.05 |
| Prop-50 | 8,490 | 68.87 | 45.00 | 47.88 | 49.76 | 50.37 |
| Absent-50 | 8,491 | 68.97 | 46.59 | 48.92 | 50.06 | 50.41 |
| E2-all | 15,294 | 81.20 | 49.50 | 55.57 | 60.05 | 54.12 |
| E2A-all | 14,862 | 84.03 | 53.61 | 59.95 | 62.86 | 57.48 |
| Joint | 15,898 | 85.17 | 54.61 | 60.80 | 64.18 | 58.17 |
| Atomic | 10,495 | 80.14 | 49.56 | 54.59 | 58.28 | 53.99 |
| Raw | 19,217 | 99.54 | 48.46 | 63.08 | 71.15 | 48.47 |

Raw in all uniform tables factors dates. The reversible speaker encoding additionally lowers raw to 17,907 tokens and 26,882 bytes. It yields identical records at every update. [Switch codec steps](tables/switch_steps.csv). Joint is the literal union of both independent writers, with both generation costs charged. It is distinct from the older JG optimizer.

## Paired changes

Each cell gives the history mean difference in percentage points, followed by a paired history bootstrap interval. There are only seven paired units. Intervals describe sensitivity to weighting those histories, with no adjustment for exploratory comparisons. Identical intervals at zero mean all seven observed differences are zero. This does not show population equivalence.

| Policy | Reference | Full Δ [95%] | 256 Δ [95%] |
|:--|--:|--:|--:|
| E3-50 | E0 | +1.24 [+0.63, +1.86] | -1.17 [-2.16, -0.26] |
| E2-50 | E1-50 | -0.74 [-1.60, +0.20] | -1.15 [-2.00, -0.10] |
| E3-50 | E1-50 | -1.49 [-2.23, -0.62] | -1.54 [-2.43, -0.55] |
| E4-50 | E3-50 | -0.41 [-0.98, +0.24] | +0.09 [-0.63, +0.83] |
| E5-50 | E3-50 | -0.49 [-1.00, +0.01] | +0.11 [-0.61, +0.84] |
| E5-50 | E5R-50 | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| E5-50 | E0 | +0.75 [+0.16, +1.55] | -1.06 [-1.73, -0.34] |
| Graph-50 | E3-50 | +2.96 [+2.25, +3.66] | +2.93 [+1.51, +4.13] |
| Graph-50 | E1-50 | +1.46 [+0.70, +2.37] | +1.39 [+0.24, +2.54] |
| Graph-50 | Long-50 | -0.98 [-2.31, +0.37] | -0.60 [-1.89, +0.51] |
| Long-50 | E3-50 | +3.93 [+2.29, +5.72] | +3.53 [+2.82, +4.37] |
| Long-50 | Mass-50 | +0.40 [-1.46, +2.06] | -0.27 [-1.53, +0.85] |
| Mass-50 | E0 | +4.77 [+3.55, +6.08] | +2.62 [+0.95, +4.37] |
| MassRisk-50 | Mass-50 | -1.04 [-2.92, +0.78] | -0.90 [-2.31, +0.36] |
| E2A-50 | Long-50 | +0.09 [-2.20, +2.75] | -0.74 [-2.46, +1.20] |
| Prop-50 | Absent-50 | -0.09 [-1.42, +1.10] | -1.03 [-2.24, +0.11] |
| E2A-25 | Atomic | -12.43 [-15.57, -9.74] | -6.68 [-8.69, -4.70] |

## Delivery intervention

Each row compares mixed memory with E0. We kept the actual ranking, suppressed repaired passages after ranking, then refilled 256 tokens with original events in their new order. Filtered delivery tests the direct effect of occupying the prefix, conditional on the new order. It leaves any effects of lexical competition and new adjacent pairs in place. A recovered loss is one previously successful delivery restored by that intervention. Gains and losses here are pooled counts. The last two columns count newly complete memories and how many of those delivered complete evidence. They can be much smaller than all retrieval gains because many rank changes concern already-preserved evidence.

| Policy | Extra tokens | Filtered % | Actual % | Gains | Losses | Recovered | New full | Delivered |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| E1-50 | 33.76 | 45.79 | 47.64 | 23 | 19 | 4 | 28 | 18 |
| E2-50 | 36.64 | 45.07 | 46.50 | 15 | 23 | 1 | 20 | 11 |
| E2A-50 | 78.14 | 44.65 | 48.89 | 44 | 29 | 6 | 53 | 33 |
| E3-50 | 35.38 | 44.99 | 46.10 | 13 | 25 | 2 | 13 | 8 |
| E4-50 | 36.28 | 44.97 | 46.19 | 14 | 25 | 2 | 9 | 8 |
| E5-50 | 36.50 | 45.07 | 46.22 | 13 | 24 | 2 | 8 | 7 |
| E5R-50 | 35.96 | 45.07 | 46.22 | 13 | 24 | 2 | 8 | 7 |
| Graph-50 | 34.10 | 46.11 | 49.03 | 37 | 19 | 4 | 42 | 26 |
| Long-50 | 39.04 | 46.09 | 49.63 | 37 | 14 | 3 | 51 | 33 |
| Mass-50 | 40.84 | 46.09 | 49.90 | 43 | 17 | 6 | 47 | 35 |
| Prop-50 | 67.73 | 44.98 | 47.88 | 30 | 25 | 4 | 38 | 25 |
| Absent-50 | 73.90 | 45.29 | 48.92 | 38 | 24 | 4 | 39 | 28 |
| Joint | 156.59 | 41.81 | 60.80 | 173 | 41 | 13 | 206 | 130 |

## Online maintenance and retrieval

All 4B and 8B logical input plus output tokens per update count, including prefixes reused in batches. The time columns G and V are amortized batch shares in ms, excluding cold starts. CPU ms measures the local state update with generator and checker outputs cached. Retrieval is median live milliseconds after index build on 56 calls per listed policy, including question processing, cross-encoding, ranking and packing. These are component measurements. We did not measure serial interactive write latency on an isolated user session. Bytes are the compressed deployment snapshot, including its length field. The pair index is rebuilt from the snapshot. See [timing](tables/live_summary.csv) and [shared model sizes](tables/maintenance.csv) for additional costs.

| Policy | Bytes | Gen tok | Check tok | G ms | V ms | CPU ms | Query ms |
|:--|--:|--:|--:|--:|--:|--:|--:|
| E0 | 9,620 | 1,106 | 0 | 412 | 0 | 0.38 | 6.12 |
| E1-50 | 13,851 | 1,106 | 0 | 412 | 0 | 3.62 | 8.06 |
| E2-50 | 13,409 | 1,106 | 16,201 | 412 | 1,225 | 1.43 | 7.25 |
| E3-50 | 13,767 | 1,106 | 0 | 412 | 0 | 3.84 | 7.29 |
| E4-50 | 13,855 | 1,106 | 0 | 412 | 0 | 4.59 | 7.65 |
| E5R-50 | 13,841 | 1,106 | 0 | 412 | 0 | 3.40 | 7.59 |
| E5-50 | 13,845 | 1,106 | 0 | 412 | 0 | 3.64 | 7.77 |
| Graph-50 | 13,972 | 1,106 | 0 | 412 | 0 | 4.35 | 8.04 |
| Pre-50 | 13,741 | 1,106 | 0 | 412 | 0 | 3.10 | 7.47 |
| shuffle-50 | 13,632 | 1,106 | 0 | 412 | 0 | 3.69 | 6.86 |
| short-50 | 13,261 | 1,106 | 0 | 412 | 0 | 3.59 | 6.23 |
| novel-50 | 14,238 | 1,106 | 0 | 412 | 0 | 3.68 | 8.35 |
| Long-50 | 14,074 | 1,106 | 0 | 412 | 0 | 3.68 | 9.65 |
| Mass-50 | 14,069 | 1,106 | 0 | 412 | 0 | 3.36 | 9.59 |
| MassRisk-50 | 14,068 | 1,106 | 0 | 412 | 0 | 3.44 | 8.89 |
| Unpriced-50 | 13,924 | 1,106 | 0 | 412 | 0 | 6.81 | 8.28 |
| E2A-50 | 13,059 | 2,318 | 42,148 | 1,176 | 733 | 1.64 | 5.68 |
| E3A-50 | 12,893 | 2,318 | 0 | 1,176 | 0 | 4.37 | 5.56 |
| AtomExtra-50 | 13,711 | 2,318 | 0 | 1,176 | 0 | 5.79 | 5.78 |
| Prop-50 | 13,569 | 2,318 | 0 | 1,176 | 0 | 6.62 | 5.76 |
| Absent-50 | 13,772 | 2,318 | 0 | 1,176 | 0 | 4.32 | 5.75 |
| E2-all | 23,472 | 1,106 | 16,201 | 412 | 1,225 | 2.38 | 9.71 |
| E2A-all | 20,779 | 2,318 | 42,148 | 1,176 | 733 | 2.87 | 5.76 |
| Atomic | 15,343 | 1,212 | 0 | 764 | 0 | 0.68 | 5.77 |
| Raw | 27,405 | 0 | 0 | 0 | 0 | 0.66 | 11.02 |

## Acquisition and distortion

First counts success at the first eligible update. Never counts demands without success at any eligible update. Lost means earlier success followed by final failure. Retention conditions on immediate success with a later observation. Conflict includes any failed full route system with a conflicting premise. Partial is a fraction strictly between zero and one and can intersect conflict. Fraction is the highest supported premise fraction across alternatives. Stored miss is supported at rest but incomplete at 256. Masked means a prefix passed despite an incomplete full state, e.g. an incompatible record fell outside the prefix.

| Policy | First | Never | Lost | Retention | Conflict | Fraction | Stored miss | Masked |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| E0 | 62.16 | 34.67 | 0.34 | 99.47 | 0.75 | 71.15 | 17.71 | 0.00 |
| E1-50 | 65.03 | 31.83 | 0.45 | 99.33 | 0.75 | 73.85 | 20.08 | 0.00 |
| E2-50 | 64.26 | 32.68 | 0.34 | 99.49 | 0.75 | 72.94 | 20.48 | 0.00 |
| E3-50 | 63.40 | 33.43 | 0.34 | 99.49 | 0.75 | 72.13 | 20.12 | 0.00 |
| E4-50 | 62.99 | 33.84 | 0.34 | 99.50 | 0.75 | 71.90 | 19.62 | 0.00 |
| E5R-50 | 62.91 | 33.92 | 0.34 | 99.49 | 0.75 | 71.81 | 19.52 | 0.00 |
| E5-50 | 62.91 | 33.92 | 0.34 | 99.49 | 0.75 | 71.81 | 19.52 | 0.00 |
| Graph-50 | 67.29 | 30.47 | 0.34 | 99.50 | 0.75 | 74.97 | 20.15 | 0.00 |
| Pre-50 | 63.81 | 33.11 | 0.34 | 99.49 | 0.75 | 72.39 | 19.98 | 0.00 |
| shuffle-50 | 65.35 | 31.75 | 0.34 | 99.49 | 0.75 | 73.56 | 20.12 | 0.00 |
| short-50 | 62.58 | 34.01 | 0.34 | 99.47 | 0.75 | 71.68 | 19.64 | 0.00 |
| novel-50 | 65.50 | 31.68 | 0.34 | 99.49 | 0.75 | 74.03 | 20.21 | 0.00 |
| Long-50 | 68.09 | 29.39 | 0.45 | 99.34 | 0.75 | 75.71 | 20.53 | 0.00 |
| Mass-50 | 67.30 | 29.79 | 0.45 | 99.32 | 0.75 | 75.51 | 19.86 | 0.00 |
| MassRisk-50 | 65.99 | 30.84 | 0.45 | 99.32 | 0.75 | 74.81 | 19.72 | 0.00 |
| Unpriced-50 | 64.05 | 32.78 | 0.45 | 99.31 | 0.75 | 72.95 | 19.78 | 0.00 |
| E2A-50 | 68.06 | 29.30 | 0.45 | 99.36 | 0.75 | 75.57 | 21.36 | 0.00 |
| E3A-50 | 66.17 | 30.59 | 0.34 | 99.49 | 0.83 | 74.78 | 20.18 | 0.09 |
| AtomExtra-50 | 66.20 | 30.87 | 0.45 | 99.32 | 0.92 | 74.62 | 20.31 | 0.00 |
| Prop-50 | 66.27 | 30.78 | 0.34 | 99.50 | 0.83 | 74.25 | 20.99 | 0.00 |
| Absent-50 | 66.38 | 30.58 | 0.45 | 99.32 | 0.92 | 74.81 | 20.16 | 0.11 |
| E2-all | 79.92 | 18.13 | 0.67 | 99.16 | 0.67 | 84.92 | 25.75 | 0.11 |
| E2A-all | 82.78 | 15.52 | 0.45 | 99.44 | 0.83 | 87.75 | 24.28 | 0.19 |
| Joint | 84.00 | 14.38 | 0.45 | 99.45 | 1.44 | 88.56 | 24.57 | 0.19 |
| Atomic | 78.08 | 19.75 | 0.11 | 99.86 | 0.88 | 84.09 | 25.65 | 0.11 |
| Raw | 99.49 | 0.35 | 0.11 | 99.88 | 0.11 | 99.54 | 36.47 | 0.00 |

## Complete grid and Pareto comparisons

An asterisk marks nondominance when minimizing serialized text size while maximizing full and 256-token delivery. Near-ties at slightly different sizes can both qualify. The last column is full percentage points per 1,000 stored tokens averaged over histories. It is a descriptive ratio and does not estimate marginal efficiency. [Pair scores](tables/pair.csv) and [dense scores](tables/dense.csv) also report frontiers using deployed bytes and a comparison with both costs plus logical model tokens per update. Dense indexes count every key. The speaker-switch codec has identical quality to the raw row at lower cost, so it replaces the raw point when allowed.

| Policy | Tokens | Full | @1 | @3 | @5 | @10 | @20 | 128 | 256 | 512 | 1,000 | Full/1k |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| E0 ★ | 5,711 | 64.98 | 25.50 | 40.40 | 43.97 | 46.78 | 49.09 | 44.16 | 47.28 | 49.36 | 50.64 | 11.48 |
| E2-25 ★ | 6,805 | 65.56 | 24.51 | 40.12 | 44.08 | 46.11 | 47.92 | 44.37 | 46.22 | 47.83 | 48.65 | 9.72 |
| shuffle-25 | 6,995 | 65.20 | 24.75 | 39.45 | 43.66 | 46.01 | 47.95 | 43.75 | 46.20 | 47.95 | 48.75 | 9.41 |
| E1-25 ★ | 7,001 | 66.23 | 25.13 | 39.96 | 43.80 | 46.40 | 49.01 | 43.80 | 46.60 | 48.91 | 49.80 | 9.54 |
| novel-25 ★ | 7,011 | 66.09 | 25.32 | 40.13 | 44.00 | 46.64 | 48.29 | 44.20 | 46.70 | 48.57 | 49.44 | 9.50 |
| E2A-25 ★ | 7,015 | 67.71 | 24.43 | 39.85 | 43.90 | 47.46 | 49.44 | 44.50 | 47.91 | 49.91 | 51.22 | 9.74 |
| E3-25 | 7,016 | 65.32 | 24.59 | 39.68 | 43.89 | 45.62 | 47.10 | 43.97 | 45.71 | 47.10 | 47.81 | 9.39 |
| E5-25 | 7,019 | 65.54 | 24.70 | 39.61 | 43.75 | 45.96 | 47.32 | 43.83 | 46.04 | 47.33 | 48.20 | 9.42 |
| E4-25 | 7,021 | 65.54 | 24.70 | 39.63 | 43.75 | 45.96 | 47.32 | 43.83 | 46.04 | 47.33 | 48.20 | 9.42 |
| E3A-25 | 7,030 | 67.06 | 24.74 | 39.54 | 44.04 | 47.07 | 49.04 | 44.46 | 47.30 | 49.39 | 50.86 | 9.62 |
| E2-50 | 8,169 | 66.98 | 24.68 | 39.87 | 44.04 | 46.80 | 48.00 | 44.12 | 46.50 | 48.00 | 48.76 | 8.26 |
| short-50 | 8,243 | 65.65 | 24.71 | 39.73 | 43.76 | 45.62 | 47.09 | 43.97 | 46.01 | 47.17 | 47.87 | 8.05 |
| shuffle-50 ★ | 8,392 | 67.90 | 24.64 | 40.66 | 45.15 | 47.96 | 49.11 | 45.02 | 47.79 | 49.11 | 50.02 | 8.17 |
| Graph-50 ★ | 8,422 | 69.18 | 25.66 | 41.66 | 46.20 | 49.63 | 51.39 | 46.01 | 49.03 | 51.64 | 52.68 | 8.28 |
| Pre-50 | 8,426 | 66.55 | 24.67 | 40.12 | 44.22 | 46.68 | 47.87 | 44.09 | 46.57 | 47.87 | 48.80 | 7.96 |
| E2A-50 ★ | 8,427 | 70.25 | 25.03 | 40.36 | 45.11 | 48.50 | 50.51 | 45.51 | 48.89 | 50.82 | 51.75 | 8.42 |
| E3-50 | 8,429 | 66.23 | 24.86 | 39.60 | 43.87 | 46.10 | 47.60 | 43.84 | 46.10 | 47.60 | 48.52 | 7.92 |
| E5R-50 | 8,438 | 65.73 | 24.77 | 39.90 | 44.09 | 46.13 | 47.82 | 44.00 | 46.22 | 47.73 | 48.52 | 7.85 |
| Pre5-50 | 8,440 | 66.20 | 24.64 | 39.90 | 44.01 | 46.36 | 47.66 | 44.10 | 46.25 | 47.66 | 48.36 | 7.91 |
| E5-50 | 8,441 | 65.73 | 24.77 | 39.98 | 44.09 | 46.13 | 47.82 | 44.00 | 46.22 | 47.73 | 48.52 | 7.85 |
| E4-50 | 8,443 | 65.82 | 24.86 | 40.06 | 44.18 | 46.11 | 47.80 | 43.98 | 46.19 | 47.71 | 48.50 | 7.86 |
| novel-50 | 8,443 | 67.98 | 25.75 | 41.15 | 45.51 | 47.90 | 49.19 | 45.19 | 47.77 | 49.29 | 50.18 | 8.12 |
| E1-50 | 8,444 | 67.72 | 25.28 | 40.57 | 45.54 | 47.98 | 50.41 | 44.81 | 47.64 | 50.38 | 51.47 | 8.09 |
| Mass-50 ★ | 8,447 | 69.76 | 25.42 | 42.53 | 47.46 | 50.25 | 52.81 | 46.01 | 49.90 | 52.65 | 53.79 | 8.34 |
| Unpriced-50 | 8,450 | 66.77 | 24.61 | 40.18 | 44.52 | 47.15 | 48.91 | 44.13 | 46.99 | 48.80 | 49.77 | 7.97 |
| E3A-50 | 8,454 | 69.07 | 24.92 | 39.57 | 44.41 | 48.38 | 50.44 | 45.21 | 48.97 | 50.87 | 51.90 | 8.24 |
| MassRisk-50 | 8,455 | 68.71 | 25.21 | 42.33 | 46.67 | 49.51 | 51.33 | 45.64 | 49.00 | 51.35 | 52.32 | 8.19 |
| Long-50 ★ | 8,482 | 70.16 | 25.31 | 42.50 | 46.93 | 50.29 | 53.39 | 45.80 | 49.63 | 52.86 | 54.13 | 8.35 |
| Prop-50 | 8,490 | 68.87 | 25.32 | 40.25 | 44.70 | 47.66 | 49.23 | 45.00 | 47.88 | 49.76 | 50.11 | 8.18 |
| Absent-50 | 8,491 | 68.97 | 25.95 | 41.17 | 46.08 | 48.68 | 50.06 | 46.59 | 48.92 | 50.06 | 51.02 | 8.19 |
| AtomExtra-50 | 8,494 | 68.67 | 26.42 | 40.86 | 45.60 | 48.27 | 49.79 | 46.12 | 48.37 | 50.09 | 50.87 | 8.15 |
| E2-85 | 10,034 | 69.16 | 24.92 | 40.76 | 45.49 | 48.50 | 50.18 | 44.87 | 48.30 | 49.99 | 50.76 | 6.96 |
| E2A-85 ★ | 10,381 | 72.75 | 25.01 | 40.20 | 47.05 | 51.19 | 52.94 | 47.94 | 51.49 | 53.22 | 53.90 | 7.09 |
| shuffle-85 | 10,385 | 70.49 | 24.73 | 41.57 | 47.11 | 49.83 | 51.65 | 46.15 | 49.02 | 51.27 | 52.25 | 6.87 |
| E3-85 | 10,417 | 68.63 | 25.10 | 40.55 | 44.84 | 47.47 | 49.35 | 44.29 | 46.93 | 49.11 | 50.51 | 6.64 |
| novel-85 | 10,421 | 70.27 | 26.05 | 41.54 | 46.26 | 49.42 | 51.44 | 45.36 | 49.12 | 51.11 | 52.43 | 6.81 |
| E1-85 | 10,422 | 71.70 | 25.38 | 41.69 | 46.61 | 51.27 | 53.70 | 45.67 | 50.23 | 53.50 | 54.43 | 6.96 |
| E5-85 | 10,441 | 69.34 | 25.29 | 41.15 | 45.47 | 48.86 | 50.40 | 45.24 | 48.00 | 50.21 | 51.48 | 6.70 |
| E4-85 | 10,445 | 69.34 | 25.26 | 40.90 | 45.36 | 48.58 | 50.18 | 45.13 | 47.85 | 50.10 | 51.46 | 6.69 |
| E3A-85 ★ | 10,447 | 72.96 | 25.59 | 40.41 | 46.70 | 51.27 | 53.08 | 47.49 | 51.86 | 53.45 | 54.16 | 7.04 |
| Atomic ★ | 10,495 | 80.14 | 22.80 | 40.56 | 48.50 | 53.41 | 57.55 | 49.56 | 54.59 | 58.28 | 59.15 | 7.66 |
| E2A-all ★ | 14,862 | 84.03 | 27.16 | 45.65 | 53.08 | 59.22 | 62.67 | 53.61 | 59.95 | 62.86 | 64.06 | 5.71 |
| E2-all | 15,294 | 81.20 | 27.32 | 44.97 | 52.06 | 58.01 | 61.01 | 49.50 | 55.57 | 60.05 | 61.86 | 5.33 |
| Joint ★ | 15,898 | 85.17 | 27.29 | 45.81 | 53.90 | 59.99 | 63.48 | 54.61 | 60.80 | 64.18 | 65.40 | 5.39 |
| Raw ★ | 19,217 | 99.54 | 28.31 | 51.73 | 60.89 | 69.87 | 73.40 | 48.46 | 63.08 | 71.15 | 74.19 | 5.22 |

## Foils and audit uncertainty

The separate negative rows measure support for annotated adverse claims. A lower support rate is better. A foil is neither a request to answer the question nor evidence of a model's ability to abstain. The study excludes ambiguous and unlabelled cases in accordance with the earlier panel.

| Policy | Foil support in memory | Foil support at 256 |
|:--|--:|--:|
| E0 | 0.00 | 0.00 |
| E1-50 | 0.00 | 0.00 |
| E3-50 | 0.00 | 0.00 |
| E5-50 | 0.00 | 0.00 |
| Atomic | 0.22 | 0.22 |
| Raw | 0.00 | 0.00 |

Read the [audit limits](EXPERIMENTS.md) alongside the results. These estimates use prior signed semantic judgments on unchanged text. The sampling intervals above exclude annotation uncertainty. All underlying numbers are in the private CSV and compressed per-question files.
