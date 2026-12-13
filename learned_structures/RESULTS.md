# Results on locked histories

Percentages unless labeled. Each view changes the same eight histories with 42 questions each. Each mirror score uses ten pairs per graph. The main fit was chosen before evaluation. The numerical companion includes [each history](tables/test_world.csv), [all aggregate fields](tables/test.csv), [paired intervals](tables/paired.csv), [development fits](tables/screens.csv) and [natural transfer](tables/natural.csv). Empty cells mean inapplicable or unrun. Labels are mapped in [Baselines](BASELINES.md).

## Ordered evidence selection

Exact means the emitted path matches every directed edge in order including date and modality, with termination. A raw ranker receives the correct cut length. The new wording column changes report and query syntax plus status language. The alias column supplies no dictionary.

| System | Familiar words | New shared words | Invented shared words | Unmatched aliases | Invented + Foz. | New wording |
|---|---:|---:|---:|---:|---:|---:|
| random | 0.30 | 1.19 | — | — | — | 0.89 |
| length | 1.19 | 0.60 | — | — | — | 0.89 |
| name | 2.68 | 2.68 | — | — | — | 2.68 |
| bm25 | 6.55 | 6.55 | — | — | — | 6.85 |
| dense | 12.50 | 12.80 | — | — | — | 20.24 |
| hybrid | 13.69 | 12.80 | — | — | — | 17.86 |
| ce | 17.26 | 17.56 | — | — | — | 13.39 |
| linear | 24.11 | 4.17 | 4.17 | 4.17 | 1.79 | 4.17 |
| cnn | 83.63 | 3.27 | 3.27 | 3.27 | 6.25 | 1.49 |
| transformer | 85.42 | 1.19 | 1.19 | 1.19 | 3.27 | 13.69 |
| hand | 100.00 | 2.08 | 2.08 | 2.08 | 2.08 | 32.44 |
| near | 91.07 | 91.07 | 91.07 | 2.08 | 0.30 | 0.00 |
| ptrClass | 98.21 | 2.98 | 2.98 | 2.98 | 2.98 | 3.87 |
| ptrCopy | 98.21 | 66.96 | 66.96 | 2.98 | 23.21 | 3.87 |
| ptrRandom | 97.62 | 94.05 | 94.05 | 3.57 | 0.00 | 2.38 |
| ptrKeyRule | 98.21 | 94.64 | 94.64 | 4.17 | 0.00 | 0.00 |
| ptrClosedMask | 98.21 | 11.90 | 11.90 | 11.90 | 4.46 | 0.89 |
| ptrMask | 98.21 | 98.21 | 98.21 | 4.17 | 47.62 | 0.89 |
| oracle | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 |

## Familiar words · selection and containment

Full is availability of every necessary fact. Both is exact on both orders of a mirror. Tight means containment at union cost minus one on mirror questions, separately priced per representation. The last three columns use common token caps on all questions. Tight and Both columns have different denominators.

| System | Full | Exact | Both | Tight | Tight both | 48 | 80 | 128 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| random | 100.00 | 0.30 | 0.00 | 0.62 | 0.00 | 0.30 | 0.89 | 2.98 |
| length | 100.00 | 1.19 | 0.00 | 0.62 | 0.00 | 2.98 | 4.76 | 7.14 |
| name | 100.00 | 2.68 | 0.00 | 1.88 | 0.00 | 3.57 | 6.25 | 9.23 |
| bm25 | 100.00 | 6.55 | 0.00 | 3.75 | 0.00 | 12.50 | 18.75 | 25.00 |
| dense | 100.00 | 12.50 | 0.00 | 1.88 | 0.00 | 17.86 | 25.00 | 31.25 |
| hybrid | 100.00 | 13.69 | 0.00 | 2.50 | 0.00 | 19.05 | 24.70 | 28.87 |
| ce | 100.00 | 17.26 | 0.00 | 6.25 | 0.00 | 22.92 | 28.87 | 33.04 |
| linear | 49.40 | 24.11 | 0.00 | 10.63 | 0.00 | 24.11 | 24.11 | 24.11 |
| cnn | 99.11 | 83.63 | 51.25 | 75.62 | 51.25 | 83.63 | 83.63 | 83.63 |
| transformer | 90.77 | 85.42 | 82.50 | 91.25 | 82.50 | 85.42 | 85.42 | 85.42 |
| hand | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 |
| near | 93.45 | 91.07 | 96.25 | 98.12 | 96.25 | 91.07 | 91.07 | 91.07 |
| ptrClass | 98.21 | 98.21 | 100.00 | 100.00 | 100.00 | 98.21 | 98.21 | 98.21 |
| ptrCopy | 98.21 | 98.21 | 100.00 | 100.00 | 100.00 | 98.21 | 98.21 | 98.21 |
| ptrRandom | 97.92 | 97.62 | 100.00 | 100.00 | 100.00 | 97.62 | 97.62 | 97.62 |
| ptrKeyRule | 98.21 | 98.21 | 100.00 | 100.00 | 100.00 | 98.21 | 98.21 | 98.21 |
| ptrClosedMask | 98.21 | 98.21 | 100.00 | 100.00 | 100.00 | 98.21 | 98.21 | 98.21 |
| ptrMask | 98.21 | 98.21 | 100.00 | 100.00 | 100.00 | 98.21 | 98.21 | 98.21 |
| oracle | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 |

### Familiar words · components

Report is exact extraction per occurrence. Bind is both directed endpoints. Prec and Rec compare deduplicated states to the complete set of unique facts. Join uses the correct program and checks the first two edges on multi-hop paths. Plan is exact query parsing. Perfect reader and perfect state isolate different errors.

| System | Report | Bind | Prec | Rec | Join | Plan | Perfect reader | Perfect state |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| linear | 51.39 | 54.44 | 53.55 | 54.37 | 20.19 | 52.38 | 33.93 | 52.38 |
| cnn | 98.33 | 98.33 | 98.13 | 98.44 | 99.52 | 84.52 | 98.81 | 84.52 |
| transformer | 90.42 | 90.42 | 89.81 | 90.94 | 88.46 | 96.73 | 88.39 | 96.73 |
| hand | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 |
| near | 88.89 | 95.00 | 87.70 | 89.06 | 93.27 | 97.62 | 92.56 | 97.62 |
| ptrClass | 98.06 | 98.06 | 97.82 | 98.12 | 98.56 | 100.00 | 98.21 | 100.00 |
| ptrCopy | 98.06 | 98.06 | 97.82 | 98.12 | 98.56 | 100.00 | 98.21 | 100.00 |
| ptrRandom | 98.06 | 98.06 | 97.82 | 98.12 | 98.56 | 100.00 | 97.62 | 100.00 |
| ptrKeyRule | 97.50 | 97.50 | 97.20 | 97.50 | 98.08 | 100.00 | 98.21 | 100.00 |
| ptrClosedMask | 97.50 | 97.50 | 97.20 | 97.50 | 98.08 | 100.00 | 98.21 | 100.00 |
| ptrMask | 97.50 | 97.50 | 97.20 | 97.50 | 98.08 | 100.00 | 98.21 | 100.00 |
| oracle | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 |

### Familiar words · paths and dates

| System | 1 hop | 2 hops | 3 hops | Mirror | Status | Kin | Before | After |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| random | 0.78 | 0.00 | 0.00 | 0.00 | 0.00 | 3.12 | 0.00 | 0.00 |
| length | 3.12 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 8.33 |
| name | 7.03 | 0.00 | 0.00 | 0.00 | 0.00 | 9.38 | 12.50 | 0.00 |
| bm25 | 16.41 | 0.54 | 0.00 | 0.62 | 0.00 | 3.12 | 10.42 | 31.25 |
| dense | 32.03 | 0.54 | 0.00 | 0.62 | 2.08 | 31.25 | 12.50 | 50.00 |
| hybrid | 35.94 | 0.00 | 0.00 | 0.00 | 6.25 | 9.38 | 16.67 | 66.67 |
| ce | 45.31 | 0.00 | 0.00 | 0.00 | 2.08 | 6.25 | 41.67 | 72.92 |
| linear | 50.00 | 9.24 | 0.00 | 10.63 | 0.00 | 0.00 | 54.17 | 79.17 |
| cnn | 97.66 | 77.17 | 58.33 | 75.62 | 79.17 | 81.25 | 100.00 | 100.00 |
| transformer | 89.06 | 88.04 | 45.83 | 91.25 | 64.58 | 53.12 | 95.83 | 97.92 |
| hand | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 |
| near | 91.41 | 93.48 | 70.83 | 98.12 | 93.75 | 25.00 | 100.00 | 100.00 |
| ptrClass | 98.44 | 99.46 | 87.50 | 100.00 | 100.00 | 81.25 | 100.00 | 100.00 |
| ptrCopy | 98.44 | 99.46 | 87.50 | 100.00 | 100.00 | 81.25 | 100.00 | 100.00 |
| ptrRandom | 96.88 | 99.46 | 87.50 | 100.00 | 100.00 | 75.00 | 100.00 | 100.00 |
| ptrKeyRule | 98.44 | 99.46 | 87.50 | 100.00 | 100.00 | 81.25 | 100.00 | 100.00 |
| ptrClosedMask | 98.44 | 99.46 | 87.50 | 100.00 | 100.00 | 81.25 | 100.00 | 100.00 |
| ptrMask | 98.44 | 99.46 | 87.50 | 100.00 | 100.00 | 81.25 | 100.00 | 100.00 |
| oracle | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 |

## New shared words · selection and containment

Full is availability of every necessary fact. Both is exact on both orders of a mirror. Tight means containment at union cost minus one on mirror questions, separately priced per representation. The last three columns use common token caps on all questions. Tight and Both columns have different denominators.

| System | Full | Exact | Both | Tight | Tight both | 48 | 80 | 128 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| random | 100.00 | 1.19 | 0.00 | 0.62 | 0.00 | 1.49 | 2.68 | 4.76 |
| length | 100.00 | 0.60 | 0.00 | 0.62 | 0.00 | 2.68 | 4.76 | 7.74 |
| name | 100.00 | 2.68 | 0.00 | 1.88 | 0.00 | 3.57 | 6.25 | 9.23 |
| bm25 | 100.00 | 6.55 | 0.00 | 3.75 | 0.00 | 12.50 | 18.75 | 25.00 |
| dense | 100.00 | 12.80 | 0.00 | 1.25 | 0.00 | 19.05 | 24.40 | 29.46 |
| hybrid | 100.00 | 12.80 | 0.00 | 3.12 | 0.00 | 19.64 | 25.00 | 29.17 |
| ce | 100.00 | 17.56 | 0.00 | 4.38 | 0.00 | 22.32 | 27.68 | 33.04 |
| linear | 12.80 | 4.17 | 0.00 | 0.00 | 0.00 | 4.17 | 4.17 | 4.17 |
| cnn | 12.80 | 3.27 | 0.00 | 0.00 | 0.00 | 3.27 | 3.27 | 3.27 |
| transformer | 17.86 | 1.19 | 0.00 | 0.00 | 0.00 | 1.19 | 1.19 | 1.19 |
| hand | 4.76 | 2.08 | 0.00 | 0.00 | 0.00 | 2.08 | 2.08 | 2.08 |
| near | 93.45 | 91.07 | 96.25 | 98.12 | 96.25 | 91.07 | 91.07 | 91.07 |
| ptrClass | 4.17 | 2.98 | 0.00 | 0.00 | 0.00 | 2.98 | 2.98 | 2.98 |
| ptrCopy | 70.24 | 66.96 | 38.75 | 62.50 | 38.75 | 66.96 | 66.96 | 66.96 |
| ptrRandom | 96.73 | 94.05 | 88.75 | 94.38 | 88.75 | 94.05 | 94.05 | 94.05 |
| ptrKeyRule | 98.21 | 94.64 | 100.00 | 100.00 | 100.00 | 94.64 | 94.64 | 94.64 |
| ptrClosedMask | 27.68 | 11.90 | 0.00 | 1.88 | 0.00 | 11.90 | 11.90 | 11.90 |
| ptrMask | 98.21 | 98.21 | 100.00 | 100.00 | 100.00 | 98.21 | 98.21 | 98.21 |
| oracle | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 |

### New shared words · components

Report is exact extraction per occurrence. Bind is both directed endpoints. Prec and Rec compare deduplicated states to the complete set of unique facts. Join uses the correct program and checks the first two edges on multi-hop paths. Plan is exact query parsing. Perfect reader and perfect state isolate different errors.

| System | Report | Bind | Prec | Rec | Join | Plan | Perfect reader | Perfect state |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| linear | 25.00 | 55.42 | 28.18 | 28.12 | 1.92 | 15.18 | 10.42 | 15.18 |
| cnn | 40.97 | 92.78 | 42.97 | 44.38 | 0.00 | 15.77 | 8.33 | 15.77 |
| transformer | 44.44 | 90.97 | 45.73 | 47.03 | 4.33 | 8.04 | 14.58 | 8.04 |
| hand | 11.81 | 73.61 | 12.61 | 12.50 | 0.00 | 4.76 | 2.08 | 4.76 |
| near | 88.89 | 95.00 | 87.70 | 89.06 | 93.27 | 97.62 | 92.56 | 97.62 |
| ptrClass | 9.86 | 86.67 | 10.54 | 10.62 | 0.00 | 39.88 | 2.98 | 39.88 |
| ptrCopy | 78.06 | 86.67 | 76.68 | 80.00 | 61.06 | 100.00 | 66.96 | 100.00 |
| ptrRandom | 97.22 | 97.22 | 96.89 | 97.34 | 93.27 | 100.00 | 94.05 | 100.00 |
| ptrKeyRule | 97.50 | 97.50 | 97.20 | 97.50 | 98.08 | 95.24 | 98.21 | 95.24 |
| ptrClosedMask | 51.11 | 97.50 | 53.21 | 53.44 | 5.77 | 33.33 | 21.73 | 33.33 |
| ptrMask | 97.50 | 97.50 | 97.20 | 97.50 | 98.08 | 100.00 | 98.21 | 100.00 |
| oracle | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 |

### New shared words · paths and dates

| System | 1 hop | 2 hops | 3 hops | Mirror | Status | Kin | Before | After |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| random | 3.12 | 0.00 | 0.00 | 0.00 | 0.00 | 3.12 | 0.00 | 6.25 |
| length | 1.56 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 4.17 |
| name | 7.03 | 0.00 | 0.00 | 0.00 | 0.00 | 9.38 | 12.50 | 0.00 |
| bm25 | 16.41 | 0.54 | 0.00 | 0.62 | 0.00 | 3.12 | 10.42 | 31.25 |
| dense | 32.81 | 0.54 | 0.00 | 0.62 | 4.17 | 46.88 | 12.50 | 39.58 |
| hybrid | 33.59 | 0.00 | 0.00 | 0.00 | 6.25 | 18.75 | 14.58 | 56.25 |
| ce | 45.31 | 0.54 | 0.00 | 0.62 | 2.08 | 9.38 | 35.42 | 77.08 |
| linear | 10.94 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 12.50 | 16.67 |
| cnn | 8.59 | 0.00 | 0.00 | 0.00 | 6.25 | 25.00 | 0.00 | 0.00 |
| transformer | 3.12 | 0.00 | 0.00 | 0.00 | 0.00 | 12.50 | 0.00 | 0.00 |
| hand | 5.47 | 0.00 | 0.00 | 0.00 | 0.00 | 21.88 | 0.00 | 0.00 |
| near | 91.41 | 93.48 | 70.83 | 98.12 | 93.75 | 25.00 | 100.00 | 100.00 |
| ptrClass | 7.81 | 0.00 | 0.00 | 0.00 | 0.00 | 31.25 | 0.00 | 0.00 |
| ptrCopy | 78.91 | 63.04 | 33.33 | 62.50 | 64.58 | 50.00 | 75.00 | 87.50 |
| ptrRandom | 96.09 | 94.02 | 83.33 | 94.38 | 97.92 | 71.88 | 97.92 | 100.00 |
| ptrKeyRule | 98.44 | 95.65 | 66.67 | 100.00 | 100.00 | 43.75 | 100.00 | 100.00 |
| ptrClosedMask | 27.34 | 2.72 | 0.00 | 1.88 | 12.50 | 46.88 | 12.50 | 20.83 |
| ptrMask | 98.44 | 99.46 | 87.50 | 100.00 | 100.00 | 81.25 | 100.00 | 100.00 |
| oracle | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 |

## New wording · selection and containment

Full is availability of every necessary fact. Both is exact on both orders of a mirror. Tight means containment at union cost minus one on mirror questions, separately priced per representation. The last three columns use common token caps on all questions. Tight and Both columns have different denominators.

| System | Full | Exact | Both | Tight | Tight both | 48 | 80 | 128 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| random | 100.00 | 0.89 | 0.00 | 1.25 | 0.00 | 0.89 | 1.49 | 4.17 |
| length | 100.00 | 0.89 | 0.00 | 0.00 | 0.00 | 1.49 | 2.38 | 5.06 |
| name | 100.00 | 2.68 | 0.00 | 1.88 | 0.00 | 3.27 | 5.65 | 8.63 |
| bm25 | 100.00 | 6.85 | 0.00 | 0.00 | 0.00 | 8.93 | 14.88 | 21.43 |
| dense | 100.00 | 20.24 | 0.00 | 5.62 | 0.00 | 25.89 | 30.36 | 36.31 |
| hybrid | 100.00 | 17.86 | 0.00 | 2.50 | 0.00 | 23.51 | 29.17 | 33.04 |
| ce | 100.00 | 13.39 | 0.00 | 0.62 | 0.00 | 14.29 | 21.43 | 34.23 |
| linear | 16.67 | 4.17 | 0.00 | 1.88 | 0.00 | 8.93 | 8.93 | 8.93 |
| cnn | 28.27 | 1.49 | 0.00 | 1.25 | 0.00 | 2.08 | 2.08 | 2.08 |
| transformer | 32.14 | 13.69 | 0.00 | 0.00 | 0.00 | 13.69 | 13.69 | 13.69 |
| hand | 44.64 | 32.44 | 7.50 | 25.62 | 7.50 | 32.44 | 32.44 | 32.44 |
| near | 0.89 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| ptrClass | 10.71 | 3.87 | 0.00 | 0.00 | 0.00 | 3.87 | 3.87 | 3.87 |
| ptrCopy | 10.71 | 3.87 | 0.00 | 0.00 | 0.00 | 3.87 | 3.87 | 3.87 |
| ptrRandom | 21.73 | 2.38 | 0.00 | 0.00 | 0.00 | 2.38 | 2.38 | 2.38 |
| ptrKeyRule | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| ptrClosedMask | 6.55 | 0.89 | 0.00 | 0.00 | 0.00 | 0.89 | 0.89 | 0.89 |
| ptrMask | 2.68 | 0.89 | 0.00 | 0.00 | 0.00 | 0.89 | 0.89 | 0.89 |
| oracle | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 |

### New wording · components

Report is exact extraction per occurrence. Bind is both directed endpoints. Prec and Rec compare deduplicated states to the complete set of unique facts. Join uses the correct program and checks the first two edges on multi-hop paths. Plan is exact query parsing. Perfect reader and perfect state isolate different errors.

| System | Report | Bind | Prec | Rec | Join | Plan | Perfect reader | Perfect state |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| linear | 10.83 | 28.47 | 12.60 | 12.66 | 3.37 | 38.99 | 9.82 | 38.99 |
| cnn | 18.33 | 36.39 | 20.55 | 20.94 | 6.25 | 13.99 | 14.29 | 14.58 |
| transformer | 48.33 | 51.53 | 49.13 | 52.50 | 14.90 | 32.44 | 23.81 | 32.74 |
| hand | 52.78 | 52.78 | 54.59 | 57.66 | 24.04 | 100.00 | 32.44 | 100.00 |
| near | 15.42 | 64.72 | 15.24 | 16.56 | 0.00 | 0.00 | 0.00 | 0.00 |
| ptrClass | 6.81 | 20.14 | 12.71 | 12.19 | 0.96 | 48.81 | 6.55 | 52.98 |
| ptrCopy | 6.81 | 20.14 | 12.71 | 12.19 | 0.96 | 48.81 | 6.55 | 52.98 |
| ptrRandom | 18.47 | 35.14 | 21.55 | 21.41 | 1.44 | 7.14 | 10.12 | 7.14 |
| ptrKeyRule | 0.00 | 16.25 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| ptrClosedMask | 4.72 | 16.25 | 9.07 | 8.59 | 0.48 | 17.86 | 3.87 | 20.24 |
| ptrMask | 3.06 | 16.25 | 4.04 | 4.06 | 0.00 | 17.86 | 2.38 | 20.24 |
| oracle | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 |

### New wording · paths and dates

| System | 1 hop | 2 hops | 3 hops | Mirror | Status | Kin | Before | After |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| random | 2.34 | 0.00 | 0.00 | 0.00 | 0.00 | 3.12 | 2.08 | 2.08 |
| length | 2.34 | 0.00 | 0.00 | 0.00 | 0.00 | 9.38 | 0.00 | 0.00 |
| name | 7.03 | 0.00 | 0.00 | 0.00 | 0.00 | 9.38 | 12.50 | 0.00 |
| bm25 | 17.97 | 0.00 | 0.00 | 0.00 | 0.00 | 15.62 | 0.00 | 37.50 |
| dense | 51.56 | 1.09 | 0.00 | 1.25 | 4.17 | 50.00 | 35.42 | 64.58 |
| hybrid | 46.88 | 0.00 | 0.00 | 0.00 | 6.25 | 37.50 | 18.75 | 75.00 |
| ce | 35.16 | 0.00 | 0.00 | 0.00 | 0.00 | 31.25 | 6.25 | 66.67 |
| linear | 8.59 | 1.63 | 0.00 | 1.88 | 0.00 | 0.00 | 6.25 | 16.67 |
| cnn | 3.91 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 10.42 | 0.00 |
| transformer | 35.94 | 0.00 | 0.00 | 0.00 | 2.08 | 3.12 | 33.33 | 58.33 |
| hand | 46.88 | 24.46 | 16.67 | 25.62 | 18.75 | 25.00 | 41.67 | 64.58 |
| near | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| ptrClass | 10.16 | 0.00 | 0.00 | 0.00 | 0.00 | 12.50 | 4.17 | 14.58 |
| ptrCopy | 10.16 | 0.00 | 0.00 | 0.00 | 0.00 | 12.50 | 4.17 | 14.58 |
| ptrRandom | 6.25 | 0.00 | 0.00 | 0.00 | 0.00 | 25.00 | 0.00 | 0.00 |
| ptrKeyRule | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| ptrClosedMask | 2.34 | 0.00 | 0.00 | 0.00 | 0.00 | 9.38 | 0.00 | 0.00 |
| ptrMask | 2.34 | 0.00 | 0.00 | 0.00 | 0.00 | 9.38 | 0.00 | 0.00 |
| oracle | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 |

## Per-history cost on familiar language

Time in milliseconds. Write covers all six chunks, load covers state restore and lookup creation or raw indexing, and query is amortized over a batch. Weights and run-time structures are separate from zlib payload. Minimum and union are mean token costs on mirrored questions.

| System | Stored tokens | Bytes | Write | Load | Query | Minimum | Union |
|---|---:|---:|---:|---:|---:|---:|---:|
| random | 2043.75 | 1169.00 | 0.6430 | — | — | 46.27 | 83.75 |
| length | 2043.75 | 1169.00 | 0.6430 | — | — | 46.27 | 83.75 |
| name | 2043.75 | 1169.00 | 0.6430 | — | — | 46.27 | 83.75 |
| bm25 | 2043.75 | 1169.00 | 0.6430 | 1.3340 | 0.0759 | 46.27 | 83.75 |
| dense | 2043.75 | 1169.00 | 0.6430 | 966.7457 | 7.0165 | 46.27 | 83.75 |
| hybrid | 2043.75 | 1169.00 | 0.6430 | 968.0797 | 7.1021 | 46.27 | 83.75 |
| ce | 2043.75 | 1169.00 | 0.6430 | 968.0797 | 17.0999 | 46.27 | 83.75 |
| linear | 839.62 | 375.62 | 4.9930 | 0.1713 | 0.0356 | 20.45 | 39.89 |
| cnn | 830.00 | 390.38 | 7.9979 | 0.1189 | 0.0404 | 20.45 | 39.89 |
| transformer | 836.88 | 391.62 | 44.6747 | 0.1056 | 0.0644 | 20.45 | 39.89 |
| hand | 827.75 | 389.50 | 1.9444 | 0.0807 | 0.0110 | 20.45 | 39.89 |
| near | 761.12 | 453.38 | 11.4072 | 0.1418 | 0.0980 | 20.45 | 39.89 |
| ptrClass | 829.62 | 390.88 | 10.4675 | 0.1300 | 0.0464 | 20.45 | 39.89 |
| ptrCopy | 759.62 | 434.12 | 8.9271 | 0.1059 | 0.0469 | 20.45 | 39.89 |
| ptrRandom | 759.25 | 435.12 | 8.7946 | 0.1232 | 0.0460 | 20.45 | 39.89 |
| ptrKeyRule | 759.25 | 435.12 | 11.8325 | 0.1394 | 0.0584 | 20.45 | 39.89 |
| ptrClosedMask | 829.25 | 391.38 | 8.1626 | 0.1182 | 0.0479 | 20.45 | 39.89 |
| ptrMask | 759.25 | 435.12 | 8.0492 | 0.1071 | 0.0459 | 20.45 | 39.89 |
| oracle | 827.75 | 389.50 | 0.6540 | 0.1112 | 0.0271 | 20.45 | 39.89 |

## Intervention on the open key channel

| ptrMask view | Full | Conflict-free | Report | Bind | Mode | Program | Exact | Both |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Familiar words | 98.21 | 98.21 | 97.50 | 97.50 | 100.00 | 100.00 | 98.21 | 100.00 |
| New shared words | 98.21 | 98.21 | 97.50 | 97.50 | 100.00 | 100.00 | 98.21 | 100.00 |
| Invented shared words | 98.21 | 98.21 | 97.50 | 97.50 | 100.00 | 100.00 | 98.21 | 100.00 |
| Unmatched aliases | 98.21 | 98.21 | 97.50 | 97.50 | 100.00 | 4.76 | 4.17 | 0.00 |
| Invented + Foz. | 96.13 | 95.83 | 94.31 | 95.69 | 100.00 | 50.00 | 47.62 | 50.00 |
| New wording | 2.68 | 2.38 | 3.06 | 16.25 | 65.56 | 17.86 | 0.89 | 0.00 |

Gains in percentage points on new shared words for the primary copy model versus each comparison. Percentile intervals resample eight paired histories, 10,000 draws with seed 5309. Hub and tree columns separate the two synthetic topologies with four histories each. These intervals describe this generator and fit, with no multiplicity adjustment. The endpoint-only diagnostic removes relation identifiers while keeping the whole sequence, time and status.

| Comparison | Metric | Gain | 95% interval | Hub | Tree | Positive histories |
|---|---:|---:|---:|---:|---:|---:|
| near | exact | 7.14 | [4.17, 9.52] | 6.55 | 7.74 | 7 |
| near | untyped | 6.85 | [3.87, 9.23] | 5.95 | 7.74 | 7 |
| ptrClosedMask | exact | 86.31 | [85.12, 87.50] | 87.50 | 85.12 | 8 |
| ptrClosedMask | untyped | 65.18 | [61.61, 69.05] | 64.29 | 66.07 | 8 |
| ptrCopy | exact | 31.25 | [26.49, 34.82] | 27.98 | 34.52 | 8 |
| ptrCopy | untyped | 31.25 | [26.49, 34.82] | 27.98 | 34.52 | 8 |
| ptrKeyRule | exact | 3.57 | [2.38, 4.46] | 2.38 | 4.76 | 7 |
| ptrKeyRule | untyped | 3.57 | [2.38, 4.46] | 2.38 | 4.76 | 7 |
| ptrRandom | exact | 4.17 | [1.19, 8.04] | 2.98 | 5.36 | 5 |
| ptrRandom | untyped | 4.17 | [1.19, 8.04] | 2.98 | 5.36 | 5 |

### Fit sensitivity

| Seed / rate | Familiar | Shared | Closed shared | Gain (pp) | Filler | Closed filler |
|---|---:|---:|---:|---:|---:|---:|
| 17 / 0.012 | 98.21 | 98.21 | 11.90 | 86.31 | 47.62 | 4.46 |
| 17 / 0.006 | 91.07 | 95.54 | 12.50 | 83.04 | 47.32 | 5.95 |
| 53 / 0.012 | 97.02 | 97.02 | 13.39 | 83.63 | 92.56 | 9.23 |
| 53 / 0.006 | 93.75 | 96.43 | 16.07 | 80.36 | 91.37 | 12.80 |

## Intervention on the graph and language

Writer or reader wording alone uses the milder alternate template. Change is whether the first three returned edges changed under one April endpoint edit. Both worlds requires exact correctness before and after on affected mirror queries. The 29 affected questions are nested in eight graphs. World means receive equal weight. MPM is mentor → partner → mentor, excluded as an explicit training program. PMP is the reverse role pattern allowed during training. Both are probed in January in both wording orders, excluding revisits to the same edge.

| System | Ordinary | Writer shift | Reader shift | Change | Both worlds | MPM | PMP |
|---|---:|---:|---:|---:|---:|---:|---:|
| linear | 24.11 | 36.31 | 5.06 | 6.25 | 0.00 | 0.00 | 0.00 |
| cnn | 83.63 | 82.44 | 10.71 | 80.21 | 69.79 | 50.00 | 0.00 |
| transformer | 85.42 | 85.12 | 2.68 | 83.33 | 83.33 | 0.00 | 0.00 |
| hand | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 |
| near | 91.07 | 91.96 | 3.57 | 100.00 | 100.00 | 98.44 | 96.88 |
| ptrClass | 98.21 | 95.24 | 11.90 | 100.00 | 100.00 | 100.00 | 100.00 |
| ptrCopy | 98.21 | 95.24 | 11.90 | 100.00 | 100.00 | 100.00 | 100.00 |
| ptrRandom | 97.62 | 94.05 | 3.57 | 100.00 | 100.00 | 100.00 | 100.00 |
| ptrKeyRule | 98.21 | 0.89 | 0.00 | 100.00 | 100.00 | 100.00 | 100.00 |
| ptrClosedMask | 98.21 | 82.44 | 19.64 | 100.00 | 100.00 | 100.00 | 100.00 |
| ptrMask | 98.21 | 82.44 | 19.64 | 100.00 | 100.00 | 100.00 | 100.00 |
| oracle | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 |

## Training interventions on separate replication histories

Each cell is mean exact over six histories per view. A uses ordinary, alternate and implicit views. B adds invented role names. Compare rows within their block. Seeds change initialization, with training data held fixed.

| Block and policy | 17 / .012 | 17 / .006 | 53 / .012 | 53 / .006 |
|---|---:|---:|---:|---:|
| A · cnn | 59.79 | 60.58 | 60.32 | 49.87 |
| A · cfboth | 45.50 | 42.86 | 55.95 | 50.79 |
| A · unpaired | 66.14 | 55.95 | 66.01 | 43.65 |
| A · margin | 66.14 | 41.14 | 53.70 | 49.07 |
| A · orient | 64.42 | 41.67 | 62.83 | 52.91 |
| A · orientationcontrol | 61.24 | 40.87 | 53.70 | 49.34 |
| A · shortest | 51.59 | 47.49 | 53.17 | 36.64 |
| A · longest | 59.26 | 57.28 | 54.23 | 43.25 |
| B · ptrClass | 52.08 | 45.24 | 56.55 | 50.79 |
| B · ptrCopy | 67.16 | 52.28 | 63.59 | 59.82 |
| B · ptrMask | 77.28 | 67.26 | 83.93 | 75.60 |
| B · ptrRandom | 74.01 | 63.49 | 82.74 | 71.43 |
| B · ptrKeyRule | 72.52 | 66.37 | 70.54 | 64.98 |
| B · ptrClosedMask | 55.75 | 45.63 | 63.19 | 55.56 |

## Development variations without refitting

Four histories per view. Each pair of columns is exact on all questions and exact on the matched mirror subset. Changes in the number or type of queries can affect overall means. The clean view removes distractors and implicit wording together.

| Setting | cnn all | cnn mirror | near all | near mirror | ptrClosedMask all | ptrClosedMask mirror | ptrMask all | ptrMask mirror |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| bare | 88.69 | 85.00 | 92.86 | 100.00 | 99.40 | 100.00 | 99.40 | 100.00 |
| clean | 88.10 | 85.00 | 82.74 | 100.00 | 97.62 | 100.00 | 97.62 | 100.00 |
| drift | 92.34 | 85.00 | 94.35 | 97.50 | 97.98 | 100.00 | 97.98 | 100.00 |
| id | 88.69 | 85.00 | 91.67 | 97.50 | 98.21 | 100.00 | 98.21 | 100.00 |
| implicit | 84.52 | 83.75 | 87.50 | 96.25 | 94.64 | 100.00 | 94.64 | 100.00 |
| lex | 95.24 | 100.00 | 91.67 | 97.50 | 98.21 | 100.00 | 98.21 | 100.00 |
| neg | 88.10 | 85.00 | 80.36 | 97.50 | 95.24 | 100.00 | 95.24 | 100.00 |
| nested | 98.81 | 100.00 | 92.26 | 97.50 | 98.21 | 100.00 | 98.21 | 100.00 |
| nochange | 84.17 | 85.00 | 88.33 | 97.50 | 99.17 | 100.00 | 99.17 | 100.00 |
| one | 89.88 | 85.00 | 92.26 | 97.50 | 97.62 | 100.00 | 97.62 | 100.00 |
| plain | 82.14 | 71.25 | 91.67 | 97.50 | 98.21 | 100.00 | 98.21 | 100.00 |
| swap | 80.36 | 75.00 | 92.26 | 97.50 | 98.21 | 100.00 | 98.21 | 100.00 |
| three | 79.17 | 85.00 | 89.29 | 97.50 | 97.62 | 100.00 | 97.62 | 100.00 |
| unique | 88.69 | 85.00 | 91.67 | 97.50 | 98.21 | 100.00 | 98.21 | 100.00 |

## Chronological acquisition and retention

Cumulative recall of visible unique facts after each successive chunk. Retention of every correctly written tuple is guaranteed by append and duplicate suppression. Wrong tuples also persist. Only the first three chunks precede April. See [the per-session file](tables/sessions.csv) for new facts acquired immediately and missing facts recovered later. Set credit can include a correct tuple written for the wrong occurrence.

| System or case | Jan 1 | Jan 2 | Jan 3 | Apr 1 | Apr 2 | Apr 3 |
|---|---:|---:|---:|---:|---:|---:|
| cnn · test | 98.96 | 97.89 | 98.21 | 98.33 | 98.40 | 98.44 |
| near · test | 88.79 | 85.56 | 87.50 | 88.31 | 88.83 | 89.06 |
| ptrMask · test | 97.94 | 96.85 | 97.14 | 97.33 | 97.44 | 97.50 |
| ptrClosedMask · newlex | 52.95 | 54.27 | 53.21 | 53.20 | 53.37 | 53.44 |
| ptrMask · newlex | 97.94 | 96.85 | 97.14 | 97.33 | 97.44 | 97.50 |
| ptrMask · filler | 95.41 | 93.20 | 93.04 | 93.48 | 93.77 | 93.91 |
| ptrMask · newsyntax | 3.04 | 3.90 | 4.46 | 4.18 | 4.00 | 4.06 |

## Local failure analysis

This analysis follows the initial test. A relationship tag at punctuation adds a hop. The count below is over questions with the invented roles and prefix. The remaining columns use the controlled artificial inputs in the [local plan](research/LOCAL-PLAN.md). The sign of the largest non-background logit minus the background logit predicts whether that position is tagged. Moving the date three tokens away ensures it is outside the receptive field.

| Fit | Jan dots / 168 | Apr dots / 168 | Jan | Apr | Jan distant | Apr distant |
|---|---:|---:|---:|---:|---:|---:|
| 17 / 0.012 | 0 | 168 | -3.27 | 2.63 | 3.73 | 3.73 |
| 17 / 0.006 | 0 | 168 | -0.73 | 1.71 | 2.24 | 2.24 |
| 53 / 0.012 | 0 | 0 | -7.65 | -9.26 | -7.66 | -7.66 |
| 53 / 0.006 | 0 | 0 | -9.12 | -9.68 | -9.24 | -9.24 |

## Development ledger

Signed targets and observed differences are in percentage points. Warm seconds include fitting and evaluation or evaluation of a restored control. A met negative hypothesis can indicate a successful demonstration of failure. See [all hypotheses, references and next questions](LEDGER.csv).

| ID | Policy | Reference | Endpoint | Goal | Observed | Outcome | Warm s |
|---|---:|---:|---:|---:|---:|---:|---:|
| A01 | cfwrite | cnn | extract | 2 | -0.65 | missed | 0.86 |
| A02 | cfask | cnn | exact | 3 | -11.51 | reversed | 0.82 |
| A03 | cfboth | cfask | exact | 3 | -0.99 | missed | 0.83 |
| A04 | unpaired | cfboth | exact | -3 | 18.65 | reversed | 1.00 |
| A05 | margin | cfboth | pair | 5 | 45.00 | met | 1.04 |
| A06 | modepair | cnn | mode | 1 | -0.74 | missed | 0.87 |
| A07 | residual | cnn | exact | 3 | -7.74 | reversed | 0.90 |
| A08 | shortest | cnn | exact | 3 | -9.52 | reversed | 1.00 |
| A09 | longest | shortest | extract | 2 | 8.61 | met | 0.90 |
| A10 | orient | cnn | exact | 3 | 3.37 | met | 0.84 |
| A11 | straight | orient | exact | -5 | -14.29 | met | 0.84 |
| A12 | orientcf | orient | exact | 3 | -4.76 | reversed | 0.82 |
| A13 | orientnoise | orient | exact | -3 | -18.85 | met | 0.82 |
| A14 | orientationcontrol | cnn | exact | 3 | 0.60 | missed | 0.82 |
| B01 | ptrClass | cnnB | exact | 3 | 5.80 | met | 1.10 |
| B02 | ptrCopy | ptrClass | exact | 5 | 16.37 | met | 1.08 |
| B03 | ptrMask | ptrCopy | exact | 5 | 8.48 | met | 1.08 |
| B04 | ptrClosedMask | ptrMask | exact | -5 | -21.43 | met | 1.10 |
| B05 | ptrRandom | ptrMask | exact | -3 | -1.64 | missed | 1.23 |
| B06 | ptrForward | ptrMask | pair | -10 | -31.87 | met | 1.07 |
| B07 | ptrGlobal | ptrMask | exact | -3 | -28.27 | met | 1.05 |
| B08 | ptrCF | ptrMask | exact | 3 | -0.15 | missed | 1.06 |
| B09 | ptrKeyRule | ptrMask | exact | -3 | -4.76 | met | 1.04 |
| D01 | ptrDual | ptrMask | mixed | 10 | -48.81 | reversed | 1.56 |
| D02 | ptrNeg | ptrCopy | nonce | -3 | -64.88 | met | 1.22 |
| D03 | ptrDual | ptrRandom | mixed | 5 | 0.00 | missed | 1.56 |
| D04 | ptrDualClass | ptrDual | mixed | -10 | 0.00 | missed | 1.23 |
| D05 | ptrDual | ptrNeg | nonce | 10 | 89.88 | met | 1.56 |

### C diagnostic panel

Four development histories, fit 17 at .012. Each row uses one shared timing for all its probes. Baselines and key reuse are the main contrast. Writer, reader and edited graph hold other inputs fixed as in the final probe. Targets are specified in [Plan C](plans/C.md).

| Policy | Warm s | Invented | Familiar | Writer | Reader | Both worlds | MPM | PMP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| cnn | 0.59 | 4.17 | 88.69 | 86.31 | 6.55 | 87.50 | 50.00 | 0.00 |
| hand | 0.22 | 1.79 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 |
| near | 1.00 | 91.67 | 91.67 | 93.45 | 4.17 | 100.00 | 95.00 | 97.50 |
| nearClass | 0.81 | 11.90 | 11.90 | 13.69 | 5.36 | 8.33 | 0.00 | 1.25 |
| ptrClosedMask | 0.65 | 12.50 | 98.21 | 88.69 | 17.26 | 100.00 | 100.00 | 100.00 |
| ptrKeyRule | 0.59 | 94.64 | 98.21 | 1.19 | 0.00 | 100.00 | 100.00 | 100.00 |
| ptrMask | 0.65 | 98.21 | 98.21 | 88.69 | 17.26 | 100.00 | 100.00 | 100.00 |

The template fell more than three points below the copy model on invented words. The local world edit and MPM tests were easy for multiple systems. A change in question phrasing was particularly damaging. This motivated the nuisance-word round. The [natural evaluation](research/NATURAL.md) is the separate external check.
