# How carrying old fields into each version affects retrieval

**Finding.** At 192 tokens the version-based ranker placed all required original turns in the context on 57/76 answerable requests. The same source ranker with the version votes removed succeeded on 69/76. Each ranked snapshot voted again for every turn supporting an inherited attribute. Simply limiting the total weight of these votes recovered 67/76. Further intervention did not establish an advantage over source retrieval.

## Scope

The [plan](PLAN.md) fixes the first screen and [follow-up](FOLLOWUP.md) identifies interventions suggested by its results. All rankings originate in the frozen Study 10 cache. Only the source turns go to the reader in these comparisons. Indexed evidence selection is distinct from the separate reader evaluation. There are 24 original revisions, 36 transfer questions on 18 dialogues, and 16 independently written unambiguous replacements. The 16 unresolved cases and their 16 replies enter neither the positive count nor the uncertainty calculation.

We score each **intact source turn** at its actual historical index. A context contains a complete documented witness if at least one admissible set of original turns is present. This is a check against the [reviewed paths](../../data/KEYS.md). A missing path can reflect an unannotated alternative. The source order is restored for the reader. Vote links in the generated views have no evidentiary credit of their own.

**Exactness.** Whole-context equality means the delivered set exactly equals an accepted minimal source set. All 17 policies scored zero on this stringent test at 192 because they fill the budget with extra turns. As a diagnostic, prefix success asks whether any initial segment of the selected turns in priority order is exactly a sufficient set when sorted chronologically. This tests concentration of support before distractors while granting an oracle stop. A real reader must infer where to stop. The tables separately include exact top one or two, exactness at the shortest annotated path length, fractional recall, and containment under the independent reviewer's source paths.

## Main budget

|Priority for original turns|Revisions /24|Transfer /36|Resolved /16|Total /76|Exact prefix /76|
|---|---:|---:|---:|---:|---:|
|Random fixed per history|19|13|8|40|1|
|Recent first|21|20|16|57|14|
|BM25 single turns|18|26|14|58|21|
|BM25 adjacent pairs|19|32|14|65|14|
|Pairs + cross-encoder (CE)|22|34|15|71|20|
|CE + last-four bonus|22|33|14|69|13|
|Above + event votes|22|30|16|68|20|
|Above CE and bonus + atomic votes|22|31|15|68|23|
|Above CE and bonus + version votes|21|23|13|57|12|
|Version votes without recent bonus|21|27|13|61|12|
|Version destinations permuted|20|21|13|54|10|
|Latest six versions, regardless of request|21|20|14|55|15|

All 456 eligible production contexts across six original source-retrieval policies reproduced byte for byte. Relative to CE plus recency, version voting gained four complete contexts and lost 16. Giving each history equal weight yields −12.1 percentage points, 95% paired bootstrap interval [−23.3, −0.9]. Transfer alone was −27.8 [−47.2, −8.3]. Version voting versus the unconditional version control was +0.9 [−7.8, +8.6]. The proposed query-specific advantage is unsupported. Intervals cover sampling over these histories only. They use 10,000 draws with seed 86171 and no multiplicity adjustment.

- Recency produced two gains and two losses on original revisions. The difference of its gains between revisions and transfer was +2.8 points [−19.4, +25.0]. A coincident clock or calendar expression bonus for time-marked requests recovered 20/20 versus 18/20 under CE plus recency. This small subgroup cannot establish temporal understanding. Reversing the order bonus toward the oldest turns reduced overall containment to 60/76.
- Among 29 questions requiring at least two turns even on their shortest annotated route, CE retained 26, CE plus recency retained 25 and version voting retained 17. Packing the first linked group after selecting an anchor if the group fit retained 17 as well. Mean fractional coverage of the best route with version votes was 74.7%. Partial support can hide missing links.
- In 63 of 71 complete CE contexts a single deletion could invalidate all delivered witnesses. Exhaustive deletions broke 87 of 734 eligible cases, without backfill. Three of 11 contexts with multiple surviving paths still had an indispensable shared turn. This tests the structure of the delivered source sets, with the original task and annotations held fixed.

## Budget sensitivity and paired questions

|Tokens|Feasible /76|BM25 pairs|CE|CE + recent|Event votes|Atom votes|Version votes|
|---|---:|---:|---:|---:|---:|---:|---:|
|64|71|35|41|31|38|40|23|
|96|73|47|53|50|50|53|30|
|128|73|54|60|56|57|62|43|
|192|76|65|71|69|68|68|57|
|256|76|72|75|75|76|76|70|
|384|76|76|76|76|76|76|76|

Charge every original line including its speaker, source index and terminating newline in Qwen3 tokens. The final display omits the last newline. For two questions sharing a history let L be the larger of their two minimum witness prices and U the minimum price of a union of any acceptable pair of witnesses. For L ≤ B < U, a single common context of price at most B cannot satisfy both questions. Otherwise it would contain a union costing at most B, contradicting minimality of U.

Sixteen of 18 transfer pairs have a nonempty interval. No pair is inside it at 192. At the pair-specific lower boundary L, CE covers both requests on 5/16, version votes on 2/16 and recent first on 0/16. At 192 the same pairs yield 16/16, 8/16 and 5/16. Even at 192 CE returned different turn sets for all sixteen pairs, so the interval result alone cannot diagnose query insensitivity. Pair-specific budgets depend on annotations and are used only for this stress test.

## Why changing the voting rule matters

Versions drawn from the same object reuse prior attributes. Among the first six retrieved versions or fewer if unavailable, a mean of 22.46 links pointed to only 7.91 distinct turns. Event records emitted 6.03 links to 6.03 distinct turns. In t07y the requested link is between the hotel in turn 11 and its price in 13. Turn 7 asks about a price limit and receives six votes, one from every retrieved version. The resulting pack omitted both 11 and 13. Restricting votes to the source of each snapshot change recovered both.

The [post-screen interventions](votes.py) hold all version scores, source ranks, recency weights and context budgets fixed. Version rank j starting at zero gets weight 1/(3+j). Under standard voting each distinct linked turn in that snapshot receives that entire weight, including every inherited field's source.

|Voting rule|Mean total weight|Complete at 96|Complete at 192|Exact prefix at 192|
|---|---:|---:|---:|---:|
|No version vote|0|50|69|13|
|All linked turns|4.592|30|57|12|
|Largest vote per source|2.021|47|62|24|
|Divide each vote among its links|1.182|49|66|23|
|Shrink all votes to the same total as division|1.182|50|67|22|
|Earliest turn cited by each version|1.182|41|67|12|
|Change turn only|1.182|51|69|26|

Limiting total weight without changing relative allocations accounts for most of the recovery in containment. This weakens an explanation relying solely on duplicated links. Voting for the change turn was identical to voting for the latest citation on this panel. Compared with standard voting its 192-token gain was +12.9 points by history [+4.3, +22.4]. Compared with omitting the graph its gain was +0.9 [−6.9, +7.8]. The prefix result does not establish that a reader can choose the correct stopping point. No training or deployment claim follows.

## Reproduction

Run from unified_memory with the frozen packets, contexts, rankings and reviews. The scripts write only here. No inference. The first screen took 1.17 s and the follow-up 1.19 s on this host, excluding previously paid ranking and generation. These are offline screen times. Deployed routing must pay the stored bytes and both rerankers.

```bash
./run analysis/retrieval/screen.py | tee analysis/retrieval/run.txt
./run analysis/retrieval/votes.py | tee analysis/retrieval/votes.txt
./run analysis/retrieval/intervene.py | tee analysis/retrieval/intervene.txt
```

[Cases](details.csv) · [All budgets](summary.csv) · [Paired differences](paired.csv) · [Deletions](drop.csv) · [Pair boundaries](twins.csv) · [Timings](runtime.csv) · [Vote cases](vote_cases.csv) · [Vote summary](vote_summary.csv) · [Reader contexts](contexts.json)

The [reader intervention exporter](intervene.py) independently constructs four context variants for all 108 requests using only decoded packets and cached scores, including the 32 ambiguity and reply cases excluded above. It accepts no gold key. The full screen's ranking function receives no target, path or future information. The evaluator supplies all outcome-dependent thresholds and labels separately.
