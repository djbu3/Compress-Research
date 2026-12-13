# Stress test of the storage comparison

**After adding stronger comparators, no mean byte win remained above 25% unique references.** This threshold describes this finite grid after inspection. The [predeclared follow-up](../plans/COLLISION.md) asked about 50%. Neither threshold constitutes a general lower bound.

## What the comparator preserves

Every plan retains its current tuple and the exact set of earlier distinct tuples. This answers same-version existential queries of *any* width and identifies all matching owners. It discards order, repeat counts, interleaving and evidence of supersession outside the current tuple. These omissions rule out general rollback and deletion of a particular occurrence.

Four fields of ordinal values in 0 through D−1 give U = D⁴ tuples. For each plan, remove the current tuple a from its support and relabel larger IDs down by one. If m other distinct IDs remain, their colexicographic rank takes values in 0 through binom(U−1,m)−1. For sorted IDs x₁,…,xₘ it equals the sum of binom(xⱼ,j). Pack those ranks as mixed-radix digits followed by the latest IDs and noncurrent counts for every plan. The common count radix C is one plus the largest noncurrent count. For these horizons C ≤ 256. Encoding needs one byte for C−1. Longer streams need a wider field or variable-length integer.

The state costs four header bytes (codec, number of plans, D, C−1), one flag byte and one byte-rounded payload whose bit count before rounding is the ceiling of log₂ of

    (U C)ⁿ × ∏ᵢ binom(U−1,mᵢ).

The same DEFLATE option as the other controls can compress the header and payload. There is no extra coordinate dictionary in this typed universe. A language interface would have to pay for one. The decoder needs neither the original stream nor the next question. No query index is stored. Rebuilding owner matches from the decoded sets could be slower than direct lookup. This study tests size and invertibility only.

## Verification and comparison

Run from the study directory with the cached collision and transfer traces present.

```bash
./run checks/ranked.py | tee logs/ranked.txt
```

The script exhaustively checks ranks in universes of size 1 through 9. It regenerates the seeded inputs, carries the last decoded state forward between checkpoints and verifies all supports and current tuples against the full prefix in the evaluator. These 1,280 round trips support 3,840 seed-by-width comparisons. Widths share the same packet. The check also recomputes delta costs for the original grid, matching every cached delta cost on transfer. See [output](../logs/ranked.txt) and [all 384 ten-seed means](../results/ranked.csv).

|Comparison under the same codecs on both grids|Original grid|Transfer grid|
|---|---:|---:|
|Mean byte wins for the action table, choosing the cheapest alternative per stream|107/192|95/192|
|Mean wins versus the cheapest fixed alternative in each condition|107/192|95/192|
|Largest mean unique fraction in a winning cell|20.73%|22.66%|
|Mean wins at or above 50% unique|0|0|

For compatibility with staged results, `best_alt` is the mean of the best available alternative per seed including rank and delta where the latter was originally present (transfer only). `saving` subtracts the action code size from that mean. This gives 109 original-grid and 95 transfer wins. The matched comparison above uses `saving_with_delta`, adding delta everywhere. `fixed_alt` is the smallest condition mean for any single alternative, including delta everywhere. The alternatives are owner incidence, two full-tuple set codecs, the ordered log, the ordered change codec and ranked sets. Each packet identifies its own format.

At 8 plans, D=7, 512 independent arrivals and width 3, the apparent advantage of 563.8 versus 657.9 bytes disappears against 435.3 bytes for exact ranked sets. At 8 plans, D=9, 1,024 independent arrivals and width 3, action costs 1,121.0 bytes and rank costs 918.4. The highest-uniqueness transfer win is just one byte, 36 versus 37. These outcomes are sensitive to format overhead and the cost of state lookup. Neither counts nor maxima over this nested grid are independent statistical trials. A better codec for the action table might move the crossover.
