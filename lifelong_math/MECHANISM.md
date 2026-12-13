# Why shared survival and complete delivery diverge

[Interactive evidence](EXPLORER.html) · [Proof and assumptions](MATH.md) · [All-route results](tables/boolean_summary.csv) · [Transfer controls](transfer/REPORT.md)

## 1. Intervene on dependence and keep marginal exposure fixed

With one coin per date, each original line is still included with probability one half. A positive conjunction may now survive with fewer successful coins. Alternative sufficient witnesses can turn into a single point of failure. In the raw comparison, 421 of 1,001 questions improved in full support, 80 worsened and the rest tied. All 80 harmed cases had alternatives. Twenty-seven changed the sign of the effect between .10 and .75 admission. For example in history 42 question 179, support requires two descriptions of a reaction with multiple witness groups. The shared-date effect was +8.74 points at .10 and −4.98 at .75. A fixed single-route approximation misses that reversal. [Case rows](tables/test/paths.csv)

The exact population calculation gives a 6.50-point raw gain at .5, or 7.28 with expected tokens matched by adjusting the probability for fewer date headers. The within-history token standard deviation grows from 419 to 1,866 on average at .5. Date-sharing cannot be advertised as strict-cap optimization. With adjacent pairs instead, the raw gain is 1.08 points, versus 0.36 for shuffled pairs and 0.58 for lexical matching within date. The pattern also holds on event and atomic statements. Similar text can provide substitute witnesses. These comparisons alone cannot identify why lexical grouping underperformed.

## 2. Intervene on rank competition

The single-route diagnostic uses one independent coin per passage. For each last required position we count all earlier competitors. A separate calculation keeps the observed competitor groups but makes them independent of target survival. The difference after reconnecting them is always nonpositive. Here are contributions in percentage points, using the path in the [proof](MATH.md). Rounding is independent.

| Fixed scorer, phase and support | Cases | Background | Survival | Forced load | Net at 256 |
|---|---:|---:|---:|---:|---:|
| LoCoMo raw, MiniLM, one witness record | 389 | +0.18 | 0 | −0.81 | −0.64 |
| LoCoMo raw, MiniLM, repeated day required | 188 | +0.08 | +5.41 | −0.57 | +4.92 |
| LongMemEval-S, all eligible, length reference 100 | 420 | +0.43 | +0.02 | −1.94 | −1.48 |
| HotpotQA, all support | 7,404 | +0.47 | +0.65 | −0.94 | +0.18 |
| HotpotQA, distinct articles | 4,990 | +0.55 | 0 | −1.10 | −0.54 |

The LoCoMo rows exclude alternatives and negative witnesses. The complete model uses line coins, including shared decisions for records split from one line. Avoid subtracting rows from the two models as if they differed only in population. The [criterion](tables/prefix_eligibility.csv) excludes 394 raw questions. Exact prefix sums in the complete model verify the preservation marginal independently for every scored case. A separate [controlled random test](tables/area.csv) passed the area and partial-sum inequalities for 2,000 instances, with maximum absolute error 5.25 × 10⁻¹⁴ or less. In 1,715 the background contribution had both signs across thresholds.

**Transfer controls.** BM25 has a changing corpus, so the fixed-rank result does not simply apply. In a randomized LongMemEval-S intervention on 165 singleton cases, sharing the target session conditional on target survival reduced conditional retrieval by 2.86 points [−4.40, −1.47]. Mean same-session outrankers rose from 0.611 to 1.219. A second fixed scorer without dynamic IDF also produced a negative net effect. Even oracle ordering could fit every marked message at 256 in just half the cases with a possible joint-survival benefit. [Design, tapes and sensitivity](transfer/REPORT.md)

## 3. A remedy that failed

The [next prediction](design/order.md) was that taking each session's first hit before its second would help leading targets and penalize buried ones. If all required items already lead their session, this stable reordering cannot add a higher-ranked competitor before the last requirement. Under shared admission a retained session keeps its internal order. The leading guarantee follows pointwise. Conversely, the second hit from even the best group must wait for all present groups.

At .5 on raw MiniLM, leading cases gained 1.79 points. Other simple cases fell from 12.56% to approximately zero. The all-route effect was −7.37 points [−9.35, −5.55]. E5 also lost 9.28. LongMemEval-S leading cases gained 2.34 points while the rest lost 2.15, with aggregate change −0.40 [−1.24, +0.40]. A blanket diversification rule cannot distinguish which neighbor is actually needed. [LoCoMo](tables/interleave.csv) · [LongMemEval-S](transfer/extra_order/REPORT.md)

## 4. Representation geometry changes rank

For unit target x, companion y and query q, a normalized centroid has score (s+t)/√(2+2c), where s=q·x, t=q·y, c=x·y and c>−1. The centroid hurts exactly when t < s(√(2+2c)−1). A useful companion can help even if it is less similar to the query than the target. This identity does not describe nonlinear joint encoding.

Replace only the target key, keeping other keys and corpus size fixed. For the 1,097 raw targets whose adjacent record was outside every documented positive witness, the average change in reciprocal rank was −.131 for a MiniLM centroid and −.062 for a contextual pair. The 97 targets with another documented witness had +.019 and +.028 respectively, with uncertainty spanning zero. E5 on the 1,097 gave −.039 and −.071. Contextual encoding did not consistently repair centroid dilution. These are atom-target instances and can share a question. The companion label does not imply topical irrelevance.

A new FP32 MiniLM intervention pooled all positions, then only target token positions in the same forward pass, and swapped in a length-matched other-date companion. In 153 raw nonwitness cases, full pooling reduced query cosine by .0210 [−.0318, −.0101]. Target-only pooling relative to the target alone gave −.0023 [−.0099, +.0051]. A swapped full pair lost .0284. This isolates pooling participation as a plausible contributor in this sample. It neither identifies a causal attention head nor evaluates the storage cost of additional keys. [Key results](tables/test/geometry_summary.csv) · [Hidden-state experiment](tables/test/cpu_summary.csv) · [Quantity, time, polarity, relationship and compressibility checks](screens/README.md)

## 5. Why more reranking did little at tight caps

For a fixed state, partition pair-minus-single success into rescues of stored misses, damage to stored hits and the net change when full support fails. The latter can occur through conflict masking. Even a perfect reranker restricted to genuinely stored evidence has little room when the singleton already recovers almost everything available.

| Event diversity cap | Stored misses with singles | Rescued | Damaged | Net exceptions | Net change | Newly adjacent text pairs |
|---|---:|---:|---:|---:|---:|---:|
| 1,000 | 0.45 | 0.28 | 0.65 | 0 | −0.37 | 64.4% |
| 1,500 | 2.23 | 1.16 | 0.52 | 0 | +0.64 | 56.5% |
| 3,000 | 9.58 | 2.78 | 1.38 | +0.09 | +1.49 | 39.6% |
| 6,000 | 21.46 | 6.39 | 2.48 | 0 | +3.91 | 1.5% |

The same upper bound of 32 scored units applies. The number of tokens per unit differs. On raw diversity, even at 6,000, 80.1% of displayed neighboring text pairs did not occur side by side in the original normalized stream and the pair gain was still +2.00 points. This weakens a story based solely on broken adjacency. The opportunity to rescue a miss also changed. The original adjacency check was offline, with no links retained by the deployed ranker. [Rescue counts](tables/ce_account.csv) · [Per-question switches](tables/ce_queries.csv)

Concrete checks at event diversity 3,000 include history 42 question 80, where singles recovered all tournament premises and pairs missed some, and history 42 question 0, where pairs rescued a friendship route. For history 48 question 19 the prefix can hide a conflict around dated travel. Treat such cases as audit priorities. A separate 1,000-token density trace in history 42 question 0 has 26 supported updates followed by three misses. [Timelines](tables/lifetime.csv)
