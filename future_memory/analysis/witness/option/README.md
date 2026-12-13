# Does an extra witness pay for its own storage?

**Decision.** Skip routine one-row insurance in this setting. A currently redundant row sometimes reduces later storage. Its typical carrying cost outweighed that benefit at this cutoff. More strikingly, an immediate *strict* improvement in next-step storage could induce a *strictly larger* final state, even when every local optimum was unique.

## What changed

The [fixed protocol](PLAN.md) preceded the run. This extends the [width study](../README.md) on the same 72 stochastic histories crossed with three widths. It reuses the same 18-step generators and the exact JSON subset solver. No independent new conversational data are represented here. The present control requires exact latest state and every same-version existence predicate on at most k fields after each update. Every trajectory passes both checks. Adding a candidate does not improve query accuracy, since every eligible candidate is already redundant for this operation family.

Store distinct versions through step 9. At step 10 select a minimum serialized-byte cover from those versions plus the arrival. This defines **skip**. Every excluded distinct row separately creates a paired branch, identical except that the row is also retained at step 10. From step 11 onward each branch separately minimizes from its own previous bytes and the arrival. No side channel, forgotten-row lookup or persistent cache is available. A row may be evicted immediately after its one guaranteed step. The same future arrives in every branch. The cutoff and policy are fixed globally.

Measure final bytes, maximum persistent snapshot bytes and the sum of snapshot byte lengths over steps 10–18 inclusive (area, in byte-steps). This includes the up-front cost. With full-state rewrite the same sum is logical bytes rewritten. The sum assumes equal time between updates and excludes transient optimizer RAM, storage-engine logs and old snapshots. Full-window columns include steps 1–9 as well. Gains are skip minus alternative. All counts include the full compact JSON array and current-last convention. The packed binary codec from the parent study is outside this screen.

## Candidate interventions

Of 216 stochastic history-width cases, 109 offered at least one excluded row, for 330 candidate additions. These are paired interventions within histories, with more weight on cases offering more candidates. The [tables](TABLES.md) break out every family and width. In the CSV and tables, k=0 denotes aggregation over all widths.

|Metric against skip|Smaller|Same|Larger|Mean saving|
|---|---:|---:|---:|---:|
|Next snapshot|45 (13.64%)|285|0|2.19 B|
|Final snapshot|14 (4.24%)|302|14|−0.06 B|
|Window peak|13 (3.94%)|187|130|−6.77 B|
|Window area|18 (5.45%)|1|311|−30.98 B·steps|

Mean initial cost was 32.20 bytes. Only 10/330 (3.03%) improved both final and integrated cost. **The prediction that integrated wins would be rarer than final wins failed.** Temporary reductions can repay the addition before the states meet again. Conversely, 10 of 45 strict next-step wins eventually led to strictly worse final bytes. There was no extra-row opportunity at widths two and three on the diverse histories at this cutoff.

## Policies

The heuristic scores a candidate using only the step-10 cover and the candidate. For each kept row i, count nᵢ of its uniquely witnessed projections also supported by the candidate. Rank by the sum of nᵢ nⱼ across distinct unordered pairs of kept rows divided by candidate byte cost. Adding a row that overlaps obligations of multiple witnesses might permit joint substitution after later arrivals. The rule always adds one when available. Uniform averages outcomes over every candidate in that case, including each trajectory's own peak. With no candidates all three policies coincide. The two hindsight choices may also skip, minimizing either area or final size separately. They only bound policies limited to **one extra row at step 10 and the prescribed subsequent minimizer**.

The 216 cases now have equal weight. Mean area was 2,356.59 for skip, 2,369.69 heuristic and 2,370.84 uniform. Heuristic area improved 11 cases and worsened 98, with 107 ineligible. Its final mean was 306.78 bytes versus 307.07 skip. Choosing the best action with hindsight for area still saved only 5.02 byte-steps on average (0.21%), improving 15/216 cases. Choosing for final bytes saved 1.33 bytes on average and improved 12/216. [Full tables](TABLES.md) also include continuously maintaining an ordered log, distinct versions, rolling minimization from step 1 and the offline observed-subset optimum at every prefix. The offline control can access earlier rejected rows. It is a size bound under this JSON format, with no deployment claim. Rolling minimization from the start cost 3,476.94 byte-steps across all 18 arrivals versus 3,605.31 for skip. The early accumulation of candidates costs real storage.

A [follow-up](FOLLOWUP.md) used 5,000 paired bootstrap draws over 24 seed indices, each retaining all widths and families, to describe variation inside these generators. The 95% percentile interval for heuristic area **savings** was [−18.25, −7.22] byte-steps and final savings [−0.63, 1.27] bytes. The corresponding hindsight area interval was [1.99, 8.80]. Results are conditional on the designed distributions, cutoff and horizon. They do not establish a universal holding rule.

### Positive control

Use the four-field specialist construction with two decoys. Steps 1–10 are two cycles through 0000, 0100, 1000, 0120, 1002. Steps 11–18 repeat 1122. At width one the step-10 cover retains 0120 and 1002. The heuristic correctly adds 0000 ahead of the two decoys, allowing both specialists to be dropped with the next arrival. Initial cost rises by 18 bytes, then falls by 18 bytes relative to skip at each of eight remaining steps. Thus window area falls from 477 to 351 with peak unchanged at 55 bytes. These figures hold across all 24 permutations of field order, a symmetry check on one constructed trajectory. Even here the full 18-step cost of this delayed decision is 990, versus 846 for rolling minimization from the beginning. The conclusion depends on which earlier costs are already sunk.

## Why can extra storage backfire?

At the next update the larger branch has all of skip's feasible choices. Its optimum cannot cost more. Once it selects a smaller cover, the two surviving row sets need no longer be nested. They have identical observable capabilities under the allowed continuations but different future opportunities for reusing whole rows.

For a reversal with unique optima, use two varying binary fields at width one, with each row the same length. The last listed row is current. Initially observe 00, 01, 10. The minimum keeps 01, 10. Compare adding the redundant 00.

|Decision|At cutoff|After 11|After 10|
|---|---|---|---|
|Skip|01, 10|01, 10, 11|01, 10|
|Add|00, 01, 10|00, 11|00, 11, 10|

After 11, its unique complementary row 00 lets the enriched branch discard 01. After 10, the necessary complement becomes 01. The enriched branch can no longer use it. Repeating 10 preserves the gap. Every displayed minimizer after the cutoff is unique. Exhaustive enumeration over ordered triples of distinct binary pairs, then every two arrivals, found 256 eligible sequences, all with unique minima, and 32 strict reversals. The implementation pads the two varying fields by two constant zeros. This checks a mechanism, with no assumption that these frequencies match conversational data.

## Execution and outputs

Run from this directory beside the parent study. No third-party dependencies or external services. The experiment used CPython 3.14.4 on Linux, 3.248 wall seconds, 3.247 CPU seconds and 22,616 KiB process peak RSS, including verification and CSV generation. Follow-up checks took 0.226 CPU seconds. No inference or training. Rerun in a scratch copy to preserve measured logs.

```sh
python3 -B experiment.py | tee runtime.txt
python3 -B check.py | tee check.txt
python3 -B tables.py | tee TABLES.md
```

[candidates.csv](candidates.csv) and [policies.csv](policies.csv) record per-step byte sizes and signed effects. [by_candidate.csv](by_candidate.csv) and [by_policy.csv](by_policy.csv) give aggregates including window and full-trajectory costs. [check.txt](check.txt) records the reversal enumeration and uncertainty diagnostics. The scripts import the unchanged parent serializer, solver and generators.
