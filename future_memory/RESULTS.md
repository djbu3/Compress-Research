# Measured results

The three endpoints here have different meanings. In the text test the model identifies an antecedent. In the typed stream the method must apply or reject each edit. In the collision test the question is whether even a perfect historical lookup leaves a unique target.

## Natural text and reader dependence

All original values below are counts on **23 agreed source continuations**. The separately authored follow-ups use those histories plus the excluded dialogue, 48 turns in total. Swaps require success in both of two artificial English worlds. The second reader adds three unrelated worked examples at a cost of 83 prompt tokens per request, after seeing the initial results. It uses exactly the same stored text and model. The initial result remains primary.

|Memory|Decoded tokens|zlib bytes|Original locked|With examples|Original value review|Review with examples|Follow-ups locked, initial → examples|Both worlds /12, initial → examples|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|Raw|126.2|274|8|15|9|15|19 → 21|4 → 6|
|Recent half|67.0|170|3|11|6|11|17 → 20|2 → 2|
|Longest half|87.1|212|7|14|9|14|15 → 19|5 → 4|
|Cue-rich half|81.8|196|5|10|7|11|17 → 23|0 → 1|
|Atomic|127.3|245|7|14|10|14|20 → 24|3 → 5|
|Event|65.4|156|5|15|11|17|14 → 16|2 → 4|
|Textual graph|142.3|211|3|12|6|12|10 → 16|3 → 5|
|Chronological journal|81.0|175|7|14|12|16|18 → 18|4 → 3|

For raw, the locked difference of +30.4 points has a paired 95% bootstrap interval of +13.0 to +47.8. Under value review the gain is +26.1 [+8.7,+43.5]. The difference on follow-ups is only +4.2 [−8.3,+14.6] by either criterion. Event reaches 17/23 on the secondary review with demonstrations. Its difference from raw is +8.7 [−17.4,+34.8]. The original sensitivity results and independent judgments are in [Language](analysis/LANGUAGE.md). The [second reader table](results/replicate.csv) gives all comparisons. The paired world rows in [reader deltas](results/replay_delta.csv) compare averages within pairs. The table above uses the stricter both-world count.

**Independent checks.** Two AI reviewers agreed on all 377 common distinct item/output pairs under a value-based rule. Agreement on a stricter question, whether the stored memory itself supported the target, was 135/144 after binarizing, Cohen's κ = 0.804. One reviewer found 120 supported and the other 111. They agreed on 111 supported, 24 inadequate and disagreed on nine. These judgments are correlated across methods and reviewers. Neither check calibrates correctness against humans.

Among those 111 supported cases, locked hits rose from 30 to 62 and reviewed hits from **47 to 66**. The latter includes 23 gains and four losses. The difference was +17.1 points [+6.8,+28.9], resampling 12 dialogues with replacement and keeping all corresponding cases. Of the 24 jointly inadequate memories, two and four respectively still produced accepted values. A reader can name the right value with insufficient evidence. This is why we do not equate antecedent accuracy with factual storage. See [audit](results/reliability.csv) and [bootstrap](logs/reliability.txt).

### Does a second write help?

The same four writers compressed the real prefix, then received only that memory plus subsequent source turns, starting at the original correction. The matched one-pass comparison uses the whole source clip. The reader sees no earlier hidden state. Each second artificial follow-up appends the first verbatim. Means include this addition for half the items. Writer costs charge all required passes. Separate reader runs reuse caches.

|Writer|Mean memory tokens, once → twice|Mean writer output tokens, total|Original reader /48|With examples /48|
|---|---:|---:|---:|---:|
|Atomic|182 → 290|171 → 407|20 → 12|24 → 16|
|Event|82 → 68|70 → 122|14 → 12|16 → 16|
|Journal|110 → 125|98 → 195|18 → 13|18 → 15|
|Graph|208 → 185|197 → 316|10 → 10|16 → 15|

Atomic rewriting costs more and loses eight locked hits under both readers. Paired differences by dialogue are −16.7 points [−27.1,−8.3] and −16.7 [−31.3,0]. Formatting, reinterpreting previous output and changing the context boundary all change together. This does not isolate a neural cause of forgetting. Event memory is an inexpensive **candidate view**. Its follow-up results and occasional unsupported assertions argue against discarding the original on this basis. [Cases](results/replay_cases.csv) · [Costs and counts](results/replay_summary.csv) · [Contrasts](results/replay_delta.csv).

## Controlled stream

All eight methods had perfect current state immediately before requests. For each family we average over 48 histories. B and tokens refer to the compact JSON at that point. Compressed bytes give the alternative of independently deflating that state. Timing is uncompressed Python time averaged over updates and lookup probes. Action includes justified rejection by the benchmark rule. Perfect requires all eight successive decisions.

|High churn|B|zlib B|Tokens|Write µs|Match µs|Action %|Perfect /48|
|---|---:|---:|---:|---:|---:|---:|---:|
|Global log|1945|389|771|36.6|70.6|100|48|
|Versioned atoms|3697|887|2355|95.0|130.0|100|48|
|Global deltas|1793|409|789|46.1|70.9|100|48|
|Ordered per plan|1849|337|619|34.0|54.3|100|48|
|Distinct versions + current|1447|315|488|31.4|44.1|100|48|
|Pair projections|3127|541|1036|78.1|101.6|89.3|25|
|Separate fields|1131|275|387|44.7|62.2|35.2|0|
|Latest|454|195|156|17.5|16.9|42.2|0|

The cheapest exact match for historical existence under churn was distinct versions among these JSON/zlib states. In local histories per-plan chronology cost 395 compressed bytes versus 402 for distinct sets. The global log also preserves interleaving. With only action accuracy and compressed size as axes the observed high-churn frontier is latest and distinct. Local adds field sets between latest and ordered. This frontier changes if provenance, timing or decoded context counts. See [replayed changes, ambiguity and examples](analysis/STREAM.md) and [all timings](results/eval/overview.csv). These operation families assume reliable typed input and supplied indices for initial observations. They do not establish open-domain or linguistic extraction quality.

## How much useful work can a smaller decision state do?

The second simulator compares per-cue registers (empty, sole owner or shared) with richer exact states. The 384 cells use two sets of field alphabets, 8 or 16 plans, three cue widths, eight horizons and two processes. Each cell is a mean across ten seeds. Measurements share workloads. The binary universes are declared ordinal inputs, without natural names or uncharged string dictionaries.

- The action table was smaller than the comparison codecs in **107/192** original settings and **95/192** transfer settings. It won **zero of 88** mean settings where at least half of references had one owner. Even at a post hoc 25% cutoff it won zero of 122. The largest unique fractions in winning settings were 20.73% and 22.66%. Under another code the crossover may change. [Ranked control](checks/CRITIQUE.md) · [full matched results](results/ranked.csv).
- A separate correctness check ran 2,304 additional online decisions from the action packet alone. All successors matched the full-history oracle, including 806 unique, 511 empty and 987 ambiguous cases. Mean update, decode and re-encode time was 155 µs. This test includes full state checks after every operation. See [action tests](checks/actions.py).
- On transfer, the independence model's mean absolute prediction error for unique references was **1.19 points** for independent observations. For local changes it was **6.84 points**, falling to **2.11** with the specified Markov law. Paired reduction 4.73 [4.14,5.33] points. This is a test of an exact calculation on its assumed generator with new seeds and alphabet sizes.
- Across the transfer conditions with two fields specified, **25.15%** of historical draws identified one plan. Supplying a uniformly chosen truthful third attribute raised this to **55.31%**. Even the worse of the two choices yielded 44.92%. Choosing the better one with hindsight gave 65.70%. Mean random improvement +30.16 [29.86,30.47] points. The best-choice upper bound adds 10.39 [10.02,10.77]. These are synthetic information interventions. No result implies users can always provide the extra detail. [Predictions](results/transfer/means.csv) · [ten-seed block intervals](results/transfer/intervals.csv).

The byte count for the table can fall as requests become harder. Shared labels repeat and compress well. A system can therefore be exact and cheap precisely where it has few useful actions. The [interactive figure](EXPLORER.html) separates this from the cost of storing more informative versions.

## Exact selection and delayed costs

At width two, selecting a compressed subset of witnesses saved any bytes over packed distinct versions in only 12/72 histories. Direct projection coding cost more in all 72. Locally exact selection cost more than hindsight at the final prefix in 63/216 history-width cases under JSON. In a separate one-row intervention, 18/330 additions reduced cumulative storage and 311 increased it. Among 45 next-step improvements, ten became strict losses by the final step. The tested reserve heuristic increased average cost. These experiments prompted no optimizer distillation or expensive training. [Witness results](analysis/witness/README.md) · [Reversal and exact controls](analysis/witness/option/README.md).
