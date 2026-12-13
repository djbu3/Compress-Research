# Which missing details would actually repair an evidence failure?

**The learned score predicts a verifier's omission flag much better than it predicts whether a turn would complete an evidence set.** Among raw turns that individually fit a 50% allowance, E3 scored 0.735 AUC for predicting the verifier and 0.508 for completing at least one missing endpoint. The paired mean difference across seven histories is 0.229 [0.196, 0.260], positive on all seven. At equal token cost the pooled AUCs were 0.715 and 0.400.

This is an exploratory analysis of the seven previously seen LoCoMo histories, with policies frozen before evaluation. Counts pool the 202 sessions, 1,001 positive questions and 352 event-memory endpoint misses. A **singleton opportunity** is a source turn or atomic line whose *individual* addition to all stored event reports makes at least one of these misses fully supported by a complete signed witness route. Conflicts block that route. Several lines can each repair the same demand, and a single line can repair multiple demands. Questions, witness links and opportunity labels stayed inside the evaluator. No inference or new policy training was needed.

## Is the verifier asking the right question?

The teacher asks if *any* new durable statement in the incoming turn is omitted, incomplete or distorted in the current draft. An opportunity instead requires a specific gap to survive until the end of the history, matter to a benchmark demand, and be repairable on its own. The two labels need not agree even with perfect grading.

| Raw verifier label | Turns fitting 50% | Single opportunities | P(single) | On any feasible minimal repair | P(any) |
|---|---:|---:|---:|---:|---:|
| M, omission | 2,006 | 96 | 4.79% | 241 | 12.01% |
| E, supported | 1,014 | 60 | 5.92% | 141 | 13.91% |
| N, skip | 1,379 | 14 | 1.02% | 59 | 4.28% |
| All | 4,399 | 170 | 3.86% | 441 | 10.03% |

For P(single) the M−E difference averaged −1.25 points across histories [−2.83, +0.12]. There is no clear separation of M from E in the intended direction. M includes only 96/170 single opportunities. Teacher errors, different criteria for contextual entailment, alternate support acquired later and missing annotations can all affect this contrast. A negative opportunity label says nothing about usefulness on an unmeasured future demand.

Across **all** 4,431 turns, including 32 individually too expensive, 179 turns suffice individually for 201 unique demands. Of 2,026 M turns, 102 qualify (5.03%). The unrestricted E2 writer appends all M turns for 67,076 extra tokens. It recovers 116 demands by a single selected turn and 48 more by combinations. At a 50% allowance those figures fall to 15 and 5.

## Where does the signal go?

The following AUCs are pooled over the 4,399 individually affordable turns. The first two columns use the raw model or heuristic score. Priority divides by the square root of charged tokens plus eight. E2 ranks only M, with excluded turns tied below all eligible ones. Within-session AUC restricts priority comparisons to the 116 sessions with both classes, weighting eligible positive-negative pairs equally. Same-cost AUC uses raw scores and restricts comparisons to 9,183 pairs at exactly equal charged length, potentially across different sessions. Ties count as half.

| Score | Teacher M | Single | Priority for single | Within session | Same cost |
|---|---:|---:|---:|---:|---:|
| E1 cues | .530 | .678 | .598 | .573 | .513 |
| Lexical novelty | .591 | .693 | .574 | .538 | .440 |
| Pre-draft prediction | .733 | .524 | .435 | .414 | .413 |
| E3 | .735 | .508 | .423 | .404 | .400 |
| E2 verifier | self | .577 | .494 | .495 | .518 |

Single opportunities average **46.45 extra tokens**, compared with 28.89 elsewhere. Greater length alone has 0.802 AUC for this outcome. That association accounts for much of the apparent signal in the heuristics. Normalizing scores for cost pushes many useful turns down the ranking. Equal-length comparisons still leave E3 weak. These are observational comparisons of scores. They do not show that a writer choosing the longest turns would maximize preservation per token, or that longer wording itself causes better support.

## Frozen decisions at the 50% allowance

Each session receives an extra allowance equal to the floor of half its event draft's packed token length. Each purchase costs the body including its leading space and newline. The shared date header is already present. All costs below are **additional stored text tokens pooled across histories**. The verifier's inference and atomic writer generation costs are separate from text cost. Single counts recovered demands with at least one selected line that would suffice individually. Multi covers remaining gains requiring combinations. Lost counts previously supported demands broken by the additions.

| Method | Bought | Extra tokens | Selected M | Opportunities | Single | Multi | Lost | Net |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Shuffled priority | 924 | 18,766 | 334 | 17 | 25 | 4 | 0 | 29 |
| Shortest | 1,135 | 17,723 | 371 | 5 | 5 | 1 | 0 | 6 |
| E1 | 687 | 19,131 | 255 | 25 | 27 | 1 | 0 | 28 |
| Lexical novelty | 642 | 19,123 | 292 | 26 | 28 | 1 | 0 | 29 |
| Pre-draft prediction | 819 | 19,003 | 521 | 8 | 11 | 5 | 0 | 16 |
| E3 | 811 | 19,022 | 520 | 6 | 7 | 6 | 0 | 13 |
| E2 | 791 | 17,202 | 791 | 12 | 15 | 5 | 0 | 20 |

E3 spends about 1,463 additional text tokens per net recovered demand, versus 659 for lexical novelty. The paired difference in full preservation is −1.75 points [−2.62, −0.97]. E3 captures more multi-line completions than novelty, offsetting five of the 21 single-line deficit. This decomposition concerns full support only. It does not imply that any repaired demand will be retrieved.

### Does training on synthetic failures close this gap?

| Training | AUC for teacher M | AUC for single | Same cost | Extra tokens | Opportunities / bought | Single | Multi |
|---|---:|---:|---:|---:|---:|---:|---:|
| E3 real only | .735 | .508 | .400 | 19,022 | 6 / 811 | 7 | 6 |
| Graph only | .429 | .640 | .599 | 18,973 | 35 / 650 | 40 | 2 |
| E4 mixed | .722 | .543 | .390 | 19,121 | 6 / 739 | 7 | 2 |
| E5R extra random | .720 | .541 | .387 | 19,088 | 5 / 738 | 6 | 2 |
| E5 extra adaptive | .721 | .541 | .387 | 19,110 | 5 / 738 | 6 | 2 |
| Pre5 adaptive before draft | .719 | .574 | .411 | 19,102 | 10 / 743 | 11 | 2 |

The graph-only model ranks useful single-turn opportunities better than the mixed models even when compared at equal length. It predicts the real verifier poorly. The predictive targets differ because synthetic turns have annotated proposition-level inputs. The comparison does not isolate which training distribution or label choice drove the effect. E5 and E5R produced identical single- and multi-line gain counts within each history, despite small changes in AUC and token spending. No old support was lost here. A single adaptive round provides no evidence of a benefit.

### Replacing raw turns with generated atomic proposals

All 6,083 lines fit individually, with 99 single opportunities and 349 lines on any feasible minimal repair. Here M means judged both grounded and novel. The teacher marked 5,572 M, 19 E and 492 N. Of those M lines, 91 can individually complete a missing demand (1.63%, essentially the overall 1.63%). Even the N pool contains eight opportunities under the independent inherited judgments. E3A score AUC was .833 for matching M and .492 for a single opportunity. The paired gap averaged .331 [.264, .397].

| Method | Extra tokens | Opportunities / bought | Priority AUC | Single | Multi | Lost | Net |
|---|---:|---:|---:|---:|---:|---:|---:|
| AtomExtra novelty | 19,478 | 29 / 1,651 | .503 | 31 | 5 | 1 | 35 |
| E2A verifier | 19,008 | 32 / 2,139 | .424 | 33 | 20 | 1 | 52 |
| E3A learned | 19,201 | 27 / 2,150 | .419 | 29 | 14 | 2 | 41 |
| Prop synthetic estimator | 19,449 | 33 / 1,820 | .507 | 33 | 5 | 0 | 38 |
| Absent word count | 19,457 | 30 / 1,583 | .518 | 33 | 6 | 1 | 38 |

**A single-line diagnostic is insufficient for atomic memory.** Of E2A's 17 extra net completions over AtomExtra, 15 come from combinations. The paired difference in multi-line gains averages +2.14 demands per history [1.00, 3.29]. Overall full preservation differs by +1.57 points [−0.18, 3.02]. E2A buys 488 more lines than AtomExtra. Greater coverage of short lines and the chance of forming combinations are plausible explanations. These data cannot isolate semantic judgment quality from quantity. With no allowance E2A adds 64,056 tokens and recovers 91 single plus 100 multi demands, while losing two previously supported demands. Both proposal-transfer controls achieved 38 net gains at half allowance. Every atomic arm also pays to generate the proposal pool.

## Exploratory checks after seeing the length association

| Priority | Bought | Extra tokens | Opportunities | Single | Multi | Priority AUC | Same cost |
|---|---:|---:|---:|---:|---:|---:|---:|
| E3 without price discount | 668 | 19,167 | 14 | 16 | 2 | .508 | .400 |
| Longest first | 407 | 19,397 | 43 | 49 | 2 | .802 | .500 |
| Distinct content words, discounted | 449 | 19,148 | 43 | 46 | 1 | .795 | .574 |
| Content words × E3, discounted | 516 | 19,203 | 30 | 37 | 1 | .652 | .425 |

Removing the price discount alone improves E3 by 0.54 preservation points [0.06, 0.98]. Multiplying distinct-word count by E3 cuts priority AUC on every history, mean −0.144 [−0.164, −0.123]. That persists at exactly equal lengths, −0.144 [−0.230, −0.090]. The effect on complete preservation is less certain at −1.04 points [−2.92, +0.78]. No old support was lost by these four policies. Length and word count are useful controls here. These post hoc results need independent replication.

## How much of the shortfall comes from competition for tokens?

The earlier [per-question calculation](DIAGNOSIS.md) gives each demand its own hypothetical allowance. Here every demand in the same session competes for the **same** allowance. An offline calculation uses all evaluation labels to maximize distinct singleton completions under these shared constraints. The attainable count is an upper bound on singleton gains only. Multiple lines can contribute to additional gains. No deployed method can see these targets.

| Allowed pool | Single opportunities | Individually repairable demands | Jointly attainable single gains | Lines | Extra tokens |
|---|---:|---:|---:|---:|---:|
| All fitting raw turns | 170 | 190 | 163 | 135 | 5,837 |
| Fitting M raw turns | 96 | 110 | 102 | 87 | 3,925 |
| All fitting atomic lines | 99 | 100 | 100 | 93 | 1,199 |
| Fitting M atomic lines | 91 | 91 | 91 | 85 | 1,084 |

Across raw turns, the shared constraint reduces 190 individually feasible singleton completions to 163. Restricting choices to M reduces the optimum by another 61. E2 actually gets 15 of a possible 102 singleton completions inside M. These differences are nested comparisons of optimal counts. They need not refer to the same particular questions. There is room for better prioritization **inside** the accepted pool as well as a better gate. Atomic lines are cheap to store once generated. The unrestricted atomic witness also completed one additional demand requiring a combination.

**Exact check.** For each session enumerate affordable subsets of singleton opportunities. Across sessions maintain a dynamic program indexed by the set of already covered demands having more than one possible singleton line. For equal state retain the highest count of other covered demands, breaking ties by smaller text cost. This is sufficient because a demand with only one witness cannot recur. At the end add the number of distinct repeated targets. This first gives a relaxation ignoring new cross-line conflict. Regrade all demands with the jointly chosen lines and signed witnesses. For each reported bound the witness realizes every counted singleton repair and loses no old support, proving attainability. The routine passed 50 exhaustive small controls. Only aggregate counts are exported.

## Reproduction and scope

The final CPU replay from the study root used `LIFELONG_MATH=$PWD/prior bash diagnostics/targets.sh` after the frozen models, teacher labels, original inputs and session data were available. It calls `./run diagnostics/targets.py --teacher raw atom --synthetic --controls`. The [measured cost](line_final.time) was 49.12 seconds elapsed, 46.34 seconds user CPU and 177,156 KiB peak resident memory, with no new model calls. Initial CPU passes used `./run diagnostics/targets.py`, then `./run diagnostics/targets.py --teacher raw`, then `./run diagnostics/targets.py --teacher raw --controls`. The script checks candidate text and token prices, reproduces the earlier per-demand singleton flags, and compares choices and final support with saved trajectories where present. The optimizer never writes any chosen lines or evidence links.

Intervals use 20,000 paired history bootstrap draws with seed 9101. These exploratory intervals use seven histories and do not adjust for multiple comparisons. Signed witness groups are inherited model judgments on unchanged text. They do not exhaust new inferences across partial groups. Earlier semantic reviews can err. No evidence label here is a suitable benchmark-independent training target by itself.

[Label counts](line_labels.csv) · [AUC and tie-aware top scores](line_roc.csv) · [Purchases and outcomes](line_selections.csv) · [Paired differences](line_pairs.csv) · [Shared allowance bounds](line_bound.csv) · [Code](targets.py)
