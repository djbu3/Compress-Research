# When admitting an entire session helps storage and hurts retrieval

**Research decision.** In this exposed LongMemEval-S experiment, keep independent message admission as the control. Sharing an admission decision across a session increases the chance of storing every marked message, yet lowers the probability of delivering them in a short context. The practical policy failed its preregistered adoption threshold. Unthinned BM25 retrieval remains the best measured all-marked option here if the full stream can be stored. None of these thinning rules solves semantic compaction.

[Tables](TABLES.md) include all primary budgets, rates, costs and initial failures. [Replay instructions](README.md) describe the limits of these measurements. All rates below refer to positions of benchmark-marked messages unless explicitly labeled. None licenses an inference that every necessary proposition was preserved.

## Population, protocol and prior exposure

We reused the previous split, byte spans, labels and tokenizer. There were 12 pilot histories and 488 retrospective histories with one question each. Each session arrived at its reported date, with stable ties. The evaluation driver only delivered sessions at or before the question clock. The writer received those sessions without query text, annotations or original identifiers. The question entered retrieval only after admission. Statistics used for ranking were recomputed from retained records. Candidate admission required zero model calls, prompt tokens, revision stages and semantic verification calls. No answer generation was attempted.

The old transfer archive covered this corpus. These are fresh interventions and fresh random draws on familiar data. The 12-history pilot included nine eligible cases, two with future evidence and one abstention. The test split retained 420 positive cases after removing 29 abstentions and 39 answerable cases whose marked messages or target sessions would arrive in the future. We used the release's clock literally. It can be inconsistent. The 459 non-abstaining release cases, including these 39, were evaluated analytically for storage sensitivity alone. Their expected p=.5 gain was 1.19 percentage points. The omitted cases are in [eligibility.csv](runs/eligibility.csv).

For the 29 abstentions, raw retrieval returned nonempty context at 256 tokens in 82.76% of cases. Over the initial eight draws at p=.5, independent admission yielded 75.00% and session admission yielded 71.12%. This measures context delivery alone. No abstention decision or answer was scored.

## Mechanism

Let r marked messages occur in d different sessions. Each message survives with probability p. Independent decisions produce joint survival p^r. One independent decision per session yields p^d. Summing a deterministic serialized token cost c_i per admitted message gives equal expected storage. Its variance increases from p(1−p)Σ_i c_i² to p(1−p)Σ_s(Σ_{i in s} c_i)². The variance increase is strictly positive for nonsingleton groups of positive cost when 0<p<1. Sharing can have the opposite effect on an alternative-evidence proxy. A session of size n provides at least one message with probability 1−(1−p)^n under independent admission and p under sharing.

At p=.5 the mean exact all-marked probability increased from 32.385% to 33.624%, a **1.239 point** change, with a paired history bootstrap interval of [0.770, 1.737]. Of 420 histories, 388 had r=d and therefore zero gain. The remaining 32 improved from 13.23% to 29.49%. Uniformly permuting message locations into groups with the same session sizes gives 32.76%. This global control requires the future population size and is analytical only. Using pairs within the current session gives 32.533%, versus 32.487% when messages are shuffled within the same session before pairing. The pair contrast on actual retrieval at 256 was −0.268 points [−1.399, 0.923] after eight runs. For the distinct any-message-per-target-session proxy, the expected storage probability fell from 99.38% to 32.40%. Target session sets and marked-message sessions can differ.

An oracle placing marked messages first could fit every such message into 256 tokens in 81.43% of histories. In the 32 gain-eligible histories just 50% could fit. The attainable success with that oracle rose from 27.917% to 28.810% at p=.5. This 0.893 point difference compares two ceilings. It does not bound the difference between arbitrary retrievers.

## Repetition and uncertainty

The [initial lock](LOCK.md) set the rate, hypotheses, controls and carry-forward rule. An eight-replicate grid found a storage difference of −0.149 points, compared with the +1.239 analytic prediction, and a retrieval difference of −2.054 points at 256 tokens. We retained it for transparency. A [precision check](VARIANCE-LOCK.md) then specified 64 fresh tapes plus each tape's complement. Every arriving record was kept on exactly half the draws in each policy. We averaged draws within histories and bootstrapped paired histories with 4,000 resamples. Intervals are pointwise 95% percentile intervals and do not correct for the exploratory comparisons. The number of independent histories may be smaller if questions share construction material. Tape SE is the standard error across 64 paired effects holding histories fixed.

| Endpoint | Independent % | Session % | Change in points | Interval | Tape SE in points |
| --- | --- | --- | --- | --- | --- |
| All stored | 32.34 | 33.62 | +1.28 | [0.76, 1.88] | 0.14 |
| Top 5 | 23.87 | 22.30 | −1.57 | [−2.17, −0.98] | 0.11 |
| 256 tokens | 14.88 | 13.28 | −1.59 | [−2.04, −1.15] | 0.10 |
| 1,000 tokens | 23.43 | 22.09 | −1.34 | [−1.98, −0.70] | 0.12 |
| Top 20 | 28.15 | 28.25 | +0.10 | [−0.37, 0.57] | 0.12 |

The 32 r>d histories improved by 1.07 points at 256 tokens [0.00, 2.39] and by 4.00 at 1,000 [1.44, 7.01]. The much larger r=d stratum lost 1.81 points at 256. Full unthinned BM25 retrieved all marks at 256 for 31.43% and at k=5 for 55.00%.

## Randomized local intervention

Conditional on the unique mark surviving, an L-message session has L−1 other survivors under sharing, compared with an average (L−1)/2 under independent admission. In the 165 singleton histories, other messages from that session ranked above the mark 0.615 times on average under independent admission and 1.220 under shared admission. Conditional complete retrieval at 256 fell from 54.66% to 52.54%.

The [mixed-assignment check](CROSSOVER-LOCK.md) randomized treatment per arriving session, reversed all assignments on the paired tape and used admission complements within each environment. We used 64 fresh tapes. The writer knew nothing about which session held the mark. A separate scorer picked the one observation in each condition where the unique mark survived. Other sessions have matched treatment distributions, but their realized contents may differ. [Mixed-assignment results](runs/mixed_summary.csv) show the contrast conditional on retention.

| Outcome | Independent in marked session | Shared in marked session | Difference and 95% interval |
| --- | --- | --- | --- |
| Other records retained in that session | 5.093 | 10.206 | +5.113 [4.814, 5.415] |
| Same-session outrankers | 0.611 | 1.219 | +0.607 [0.422, 0.815] |
| Other-session outrankers | 11.275 | 11.651 | +0.377 [0.120, 0.672] |
| Conditional top 5 | 80.80% | 78.61% | −2.19 points [−3.91, −0.86] |
| Conditional 256 tokens | 55.14% | 52.28% | −2.86 points [−4.40, −1.47] |

The negative contrast remains when all other sessions are assigned from the same mixture. Corpus-dependent BM25 statistics can change external rankings too. This experiment cannot apportion the effect between those statistics and same-session competition.

## Exact retrieval control

The [pointwise lock](POINTWISE-LOCK.md) and [alignment note](POINTWISE-ALIGN.md) defined two rankers without access to any population statistics. Both use unique query terms, uniform weights and saturation with k1=1.5. One uses a constant reference length of 100 words and b=.75. The other uses a constant denominator offset of 1.5. Removing records leaves the relative order of survivors exactly unchanged. These are deliberately simplified mechanistic controls.

With stable pointwise order, let D contain all distractors ranked before the last mark. For a unit price of one or a positive token price, let a be the total cost of the marks. A distractor group's cost c is just the sum of the prices of its members in D. A forced group adds c deterministically. Otherwise its generating factor is (1−p)+p z^c. Multiplying factors and summing coefficients up to budget minus a and any forced cost gives the conditional prefix success. Truncation is exact because all costs are positive. We validated this recurrence by exhaustive enumeration for four partitions on each of 40 random tiny instances. A record-by-record deletion test confirmed pointwise order consistency for the first ranker across the retrospective split.

Define I for independently admitted distractors and X for distractors sharing by session with separate coins from the marks. J instead forces the distractors in marked sessions to accompany the marks. Forcing eliminates choices and gives J≤X. Thus the change in unconditional complete recall decomposes exactly as

    p^d J − p^r I = p^r (X−I) + (p^d−p^r) X + p^d (J−X).

The terms are background correlation, survival benefit and forced competition. The last term is nonpositive, and the first can take either sign. Alternatively let Y force companions but leave all outside sessions independent. Then Y≤I, and the same change is

    (p^d−p^r) I + p^d (Y−I) + p^d (J−Y).

Each decomposition uses hypothetical partitions available only to an offline analyst. Their individual contributions depend on the order of substitution. For a fixed question with I>0 the complete condition for a strict improvement is J/I > p^(r−d). If r=d and unmarked sessions remain independently admitted, a benefit from forcing companions alone is impossible.

| Ranker and budget | Independent % | Shared % | Background, points | Survival, points | Forced, points | Total points and 95% interval |
| --- | --- | --- | --- | --- | --- | --- |
| Reference length 100, top 5 | 20.665 | 20.029 | +0.083 | +0.145 | −0.864 | −0.636 [−1.035, −0.265] |
| Reference length 100, 256 tokens | 13.067 | 11.586 | +0.431 | +0.025 | −1.937 | −1.481 [−1.914, −1.078] |
| Constant normalization, top 5 | 11.991 | 11.350 | +0.185 | +0.060 | −0.886 | −0.641 [−1.008, −0.317] |
| Constant normalization, 256 tokens | 3.405 | 2.662 | +0.553 | ≈0 | −1.295 | −0.742 [−1.065, −0.439] |

The other substitution order gives a negative forced contribution of −1.530 points for the reference length ranker at 256 tokens. For its singletons, conditional success falls from 48.08% to 45.78% when changing only required-session admissions. The same sign as the BM25 result occurs without any index-dependent reranking. Numerical agreement across rankers is incomplete, and these are separate controls. See [all pointwise outcomes](runs/pointwise_summary.csv).

## Costs, caps and deployment decision

For the 420 eligible histories, the full state averaged 115,647.64 serialized tokens and 503,879.27 bytes. In the precision replication both policies averaged **57,823.82 tokens and 251,939.64 bytes** by construction. Over all 488 retrospective attempts the corresponding half-rate means are 54,795.82 tokens and 238,694.59 bytes. At p=.5 the mean theoretical conditional variance of stored tokens across the 488 histories rose from 13.09 to 82.99 million tokens squared. Initial observed mean squared deviations from predicted means were 13.09 and 81.83 million. An equal mean cost offers no strict-cap guarantee.

At the 1,000-token hard cap, message FIFO had all marks at first availability in 45 of 420 cases and subsequently lost 44, while session FIFO acquired 20 and lost 18. At 6,000 tokens these counts were 178 acquired and 163 lost for messages, and 177 and 164 for sessions. The final all-marked storage advantage of session FIFO never reached the two-point threshold at any tested cap. FIFO was deliberately simple and fragmented by complete units. It is a control for acquisition and forgetting.

[Frontier rows](runs/frontier.csv) compare all 25 policies in the original eight-seed grid on the same 420 histories. One flag maximizes all-marked storage and all-marked 256-token delivery while minimizing stored tokens. The second also minimizes bytes and warm ranking time. Monte Carlo noise can create or remove frontier points. The matched repetition shows why the original eight draws alone should not select between half-rate admissions. Greater storage survival trades off against short-prefix retrieval there.

A separate serialized implementation reopened each state and constructed the index using just its bytes. All 112 tested states reproduced byte counts, token totals, budgeted text and prefix costs. Warm rank timing over cached record-local features excludes preprocessing and rendering. On the first 16 retrospective cases, full, independent and session median query times from the open index were 15.01, 7.03 and 14.45 ms. Median index opening times were 140.35, 61.63 and 73.00 ms. This is a small, contended CPU replay. The strict FIFO byte-only implementation counts costs again at each eviction and is intentionally slow. Timings are illustrative and cannot establish which implementation is intrinsically faster.

## Semantic check and limits

A lead model reader graded 36 distinct shuffled contexts covering 54 method-history outcomes on 18 previously sampled clock-eligible cases. It had seen aggregate results. It was blind to method keys and prior per-context grades during this reading. The sample used earlier manually specified premises, the first admission draw and the 256-token prefix. Of the 18 cases, 10 full, 7 independent and 4 shared contexts covered every stated premise by the reader's judgment. All-marked counts were 9, 6 and 3. In each condition the all-marked proxy missed one reader-positive case and had zero false positives. Any-per-target-session had one false positive in each thinned arm. The same cases and some identical contexts recur. The reader's [notes](audit/notes.md) identify a borderline clock inconsistency. This small model reading cannot certify full-corpus semantic preservation, generalization or human reliability.

The practical hypothesis worth testing next is to share admission only for units predicted to have complementary demand and little competition before the last required record. Any such estimator must be learned or specified without future benchmark questions or evidence labels. These results establish a mechanism and a failure mode. They do not validate that prospective estimator.
