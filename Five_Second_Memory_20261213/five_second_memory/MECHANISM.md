# Two ways to conceal a path error

## The budget that identifies the error

Fix one stored state and two equally likely questions. A witness is any set of retrieved records that jointly supplies a valid evidence path. Include alternative witnesses. Each emitted record costs its exact token length including its separator. Count shared records once. For question i let cᵢ be the cost of its cheapest witness. Define U as the minimum cost of the union of one witness for each question.

If two questions map to the same retrieval input, every deterministic policy returns the same order. At budget B the best possible mean complete recall for that pair is

```text
Rshared(B) = [ 1{B ≥ min(c₁,c₂)} + 1{B ≥ U} ] / 2
Rseparate(B) = [ 1{B ≥ c₁} + 1{B ≥ c₂} ] / 2
```

The first indicator follows because any success requires one affordable witness. Two successes require an affordable union. Serving a cheapest witness or a minimum union attains each bound **at the indicated budget**. For a common randomized policy, condition on the random draw. A single fixed ordering need not attain the envelope simultaneously at every budget because the cheapest standalone witness can conflict with a cheap union. The optimum considers all subsets and allows unrestricted order. This is an offline diagnostic.

**The most informative interval is max(c₁,c₂) ≤ B < U.** Both questions are affordable in isolation but a common context can solve at most one. A failure below this interval can be a capacity failure. Success above it is compatible with a representation that lost the distinction. If both questions have the very same sufficient evidence, the interval can be empty.

For example, two three-record paths costing 20 tokens per record cost 60 each. Sharing a terminal record gives a 100-token union. With different terminal records the union costs 120. At 110 tokens switching only the overlap changes the common optimum from 100% to 50%. With multiple witnesses one must minimize over the pairs, rather than taking the union of the two standalone minima. For costs a=4, b=4 and c=5, witnesses {a} or {c} for one question and {b} or {c} for the other give U=5 even though the two individually cheapest witnesses cost 8 together.

### A falsifiable extension

For B below U, let P and Q be distributions of the observed retrieval input, conditional on the same state and either question. Let f and g denote the conditional success probabilities of a shared policy against the two labels for any input. For every possible input, f+g ≤ 1. Therefore

```text
2 R = E_P f + E_Q g ≤ 1 + E_P f − E_Q f ≤ 1 + TV(P,Q).
```

Here TV is total variation distance. In the informative interval equality can be attained by a Bayes decision followed by an appropriate optimal witness when a policy knows the pair. This is the usual two-hypothesis discrimination bound. Cosine similarity of two deterministic embeddings cannot stand in for TV. For any distinct deterministic vectors TV is one. The extension to approximate collisions needs a defined noise or quantization channel. It was not tested here.

For many interpretations with weights wⱼ the shared optimum maximizes the sum of wⱼ for which at least one witness is contained in the selected records. Even one witness {a,b} violates diminishing returns. Adding b to the empty set has gain zero and adding it after a has gain one. The objective is monotone for positive evidence in this simulator. A real grader that vetoes contradictory groups can violate monotonicity. The positive-only bound must then be reformulated around feasible conflict-free contexts.

## Controlled intervention

For each anchor the two directed walks M then P and P then M require their respective two nomination records plus a pet record. The nested questions preserve word and adjacent-word counts by exchanging whole phrases, while trigrams differ. The graph executor never receives the order label, gold path or terminal. Stable reconfirmations offer alternative evidence. Enumerating subsets over the involved records verified the minima independently. The following use equal history weights.

| Test | Same terminal entity | Same terminal value | Forced reversal gives correct witness | Union range |
|---|---:|---:|---:|---:|
| 12 replication graphs, 104 paired anchors | 100% | 100% | 0% | 102–113 |
| Same anchors, partner assignment rewired | 21.81% | 24.51% | 0% | 102–134 |
| 24 held-out graphs, 160 pairs | 0% | 7.47% | 0% | 122–134 |

In town the roles are offsets on the same ring. In harbor one role advances within a five-person ring while the other changes rings at the same position. Both constructions commute, so reversing the order can select the same person via different edges. The intervention permutes partner targets while retaining degree, dates and other information. Only anchors eligible before and after enter the paired estimate. One permutation per graph limits the inference. The held-out families change that structure. Terminal equality is computed directly on the constructed facts, with no generated response.

On the held-out mirror task all standalone costs were 61–69. At 80 every pair separates capacity from representation. At 128 the conditional rule that emits both predicted routes reached 81.53% in festival and 88.19% in campus. The ranker makes the same decision for either wording within a pair. The count models sending one prediction each remained at 50%. The supplied order cue reached 100% at both budgets. The equality of measured and optimal rates for the two-route policy is specific to this construction. The two-route policy can omit other plausible paths on ordinary questions. [Pair details](tables/mirror.csv) · [by history](tables/mirror_by_history.csv) · [counterfactual log](logs/read-rep-v2.log)

## Why exact optimization can lose

The supervised linear model scores up to eight executable paths using products of three separately predicted probabilities. The list concatenates them in score order, suppresses duplicate records and appends BM25 fallback. Mass sums scores of paths containing each record. Exact enumerates feasible unions maximizing the total predicted score of paths completed under 80 tokens. The best feasible subset has an equally good subset formed from the paths it completes, so union enumeration suffices. Complexity is exponential in the small retained pool. The greedy control uses one path's score per new token.

A high predicted mass is useful only if it aligns with actual demand. Consider three records A, B, C costing four tokens each and a budget of eight. Suppose the ranked predicted paths are AB (.40), C (.35) and A (.25). The list serves AB. Exact chooses AB too because that also completes A. Now replace the third path A by a different interpretation also witnessed by C. The list still serves AB, but exact chooses C, earning .60 predicted mass. At most one of A and B still fits. If the true path is AB with probability .80, list has .80 expected success and the predicted optimum has at most .20. With calibrated demand the preferred action reverses. This is a counterexample, not an estimate of actual model calibration.

On replication, linear exact and list obtained 91.15% and 91.04%. On the shifted families list gained 55 and lost 2 against exact, +5.52 points [4.27, 6.77]. At 48 tokens exact led by 1.46 points. At 256 they tied. Under the nonlinear weights the ordering at 80 reversed, with exact at 63.96% and list at 61.87%. These results rule out a universal advantage of either decision rule. Calibration, threshold crowding and hypothesis omission are plausible explanations. We did not identify one causally.

The 16.98-point gain from linear list over single predictions [15.73, 18.23] consists of 124 single-hop, 13 multi-hop, 26 temporal and zero open gains, without a loss. This comparison also changes admissibility filtering, so it cannot isolate alternative depth. The closest control, inclusion mass, loses just one multi-hop item. [All discordances](tables/interventions.csv)

## Why the strongest text result did not transfer

The textual walk begins at a name and matches dates only after deciding whether a link to another person is needed. Compared with immediate time matching, **all 40 gains** on ordinary hidden questions were temporal. The corresponding changes to the ISO date bonus and numeral matching are jointly responsible at most. On the real tasks immediate matching gave identical primary outcomes. Exact syntax in the simulator makes this intervention unusually effective. No broader temporal claim follows.
