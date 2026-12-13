# What the writer misses without a storage limit

**Complete support was never achieved in 34.67% of eligible demands even with unlimited event storage.** That is about half of the earlier 68.02% never-supported rate under the 1,000-token density policy. The earlier 68.02% combines writer and admission failures. No conclusion about selection follows from the full 68.02% alone.

## Independent reconstruction from the existing judgments

The seven previously exposed LoCoMo histories contain 1,001 positive questions. Scores below weight histories equally, while counts pool questions. First means complete at the first update at which at least one admissible route is available in the source. Never means no eligible update has complete support. Late counts initial misses that become supported by the end. Lost counts previously supported queries whose final support fails. Fractions use the best eligible route's proportion of premises supported without contradiction.

| Uncapped representation | First | Never | Late | Lost | Final complete | Final partial | Final empty | Conflict | Fraction |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Event | 62.16 | 34.67 | 3.17 | 0.34 | 64.98 | 11.17 | 23.10 | 0.75 | 71.15 |
| Atomic | 78.08 | 19.75 | 2.16 | 0.11 | 80.14 | 6.77 | 12.21 | 0.88 | 84.09 |
| Raw | 99.49 | 0.35 | 0.16 | 0.11 | 99.54 | 0.00 | 0.35 | 0.11 | 99.54 |

The four final columns before fraction are disjoint. First and never use different time events. A final miss with a contradictory witness on any premise in any route is classified as conflict even if some other evidence is present. Perfect retrieval cannot produce complete uncontested support from wholly absent witness groups. An incomplete prefix can conceal a conflict, so a stored score need not bound the measured delivered score.

Among the 352 event endpoint misses, **232 had zero complete premises, 112 had clean partial support and eight had conflicts**. Of the 352, 348 were never supported. All four losses after earlier support arose from the same later event record in history 48 about when Jolene obtained Seraphim. A purchase a year earlier in record 20 conflicts with a purchase two days earlier in record 165. The original support remained. Four questions here reflect one underlying error. All 202 event generations ended by a stop token, with at most 395 generated tokens out of 640. Twelve of 202 atomic generations hit the length limit. The event losses cannot be attributed to hitting that cutoff.

## Complementarity across writers

| Endpoint support | Count | History mean |
|---|---:|---:|
| Both event and atomic | 596 | 59.83% |
| Only atomic | 201 | 20.30% |
| Only event | 53 | 5.15% |
| Neither | 151 | 14.71% |

Atomic supports 201/352 event misses (57.10% pooled, 59.01% averaging the seven conditional rates). Raw supports 349/352. Atomic's paired advantage over events was +15.15 points [13.34, 17.23], with all seven histories positive. At the individual premise level there were 1,645 distinct (history, premise ID) pairs. Atomic recovered 279 unsupported by events. Events recovered 75 unsupported by atomic. Twelve premises had positive unopposed support in one stream and a contradiction in the other.

Selecting the better complete answer route per question from the two writers would give 85.29%. Taking the union of all signed premise witnesses instead gives **85.17%**, a 20.19-point increase [18.39, 21.99] over event. Seven demands gained support by combining complementary premises, whereas nine became unsupported due to conflicts. A union with all raw witnesses gives 99.12%. These are offline support checks. They ignore retrieval and do not establish that every new cross-record inference is valid. Event–atomic union is not a free repair policy. Both writers would incur cost.

* History 42, question 9 needs screenplay completion and printing in January. Event record 14 dates completion, while atomic records 19–20 date printing. Together the adjudicated groups pass. The dates are why the atomic record about completion alone does not pass.
* History 42, question 64 involves a tournament win. The event record preserves a relative day. An atomic line introduces an incompatible calendar date in 2024, despite a 2022 report. Appending that line harms previously supported evidence.
* History 42, question 6 requires a three-year duration and the referent of a pronoun. Raw records 34 and 36 supply both. Neither generated writer has a complete group. A one-turn repair can also fail here.

## Is one short repair enough?

In 291/352 misses, at least one contradiction-free route lacked exactly one proposition. That does not imply a single turn suffices. Some premises require several records, and those records can include conflicting content. The following offline check counts how many questions have at least one admissible repair under a **separate hypothetical allowance for each question**. No repaired memory or selected source positions are exported. A real writer cannot know the question or spend the same allowance again for every demand.

| Extra per-session allowance | Atomic repairable / 352 | Atomic ceiling | Raw repairable / 352 | Raw ceiling |
|---|---:|---:|---:|---:|
| 25% | 193 | 84.46% | 154 | 80.30% |
| 50% | 206 | 85.78% | 304 | 94.94% |
| 85% | 206 | 85.78% | 340 | 98.83% |
| Unlimited | 206 | 85.78% | 343 | 99.12% |

At 50%, 100 of the 206 atom-repairable misses can be completed with one atomic line, and 190 of the 304 raw-repairable misses with one raw turn. Among individually repairable cases, the median cheapest support costs 18 and 50 extra text tokens respectively. The subsets differ. At 25%, 93 cases are feasible only with atomic and 54 only with raw. At 50% the corresponding counts are 27 and 125. The crossover suggests an opportunity for multiple representation scales. It does not predict the better deployable writer. Actual repairs compete for space, consume generation and verification resources and can hurt retrieval.

**Calculation.** For a route already in conflict with retained event evidence, appending cannot restore support on that route. On each other route form the family of available whole-line witness sets for each missing premise. Form all unions taking one witness per missing premise. Exclude any union containing a contradictory witness for any premise on the route, even an originally supported one. Retain inclusion-minimal sets. This pruning is exact because every later required addition to a superset is also available to the subset, and deletion cannot create a negative witness. Test each remaining set against every participating session's local allowance. Record only feasibility and minimum costs. Repeat for every alternative route.

The price of a source line equals the tokenizer length of its body including leading space and newline. A shared date header is already in the event draft. The allowance is the floor of the specified fraction of that session's full packed draft. We checked body additivity at whole-session scale. Raw fragments from split passages map back to one charged turn. Duplicate passage text can substitute only in valid record order. Even with unlimited allowance, retained event contradictions can prevent repair. The ceiling is exact within this signed-witness model. New human inference across previously incomplete groups or text changes falls outside it.

## Which demands are vulnerable?

| Minimum premises on any route | Questions | Event full | Atomic full | All signed groups joined |
|---|---:|---:|---:|---:|
| 1 | 684 | 69.13% | 82.67% | 87.67% |
| 2 | 202 | 64.72% | 78.93% | 84.83% |
| 3 or more | 115 | 41.83% | 68.35% | 71.04% |

Uncapped events support 88.21% of 119 demands with alternative routes and 61.60% of 882 with one route. Longer conjunctions give more opportunities for failure. Different route lengths, source density and repetition can all change these associations.

| Overlapping reference tags | Distinct premise IDs | Event supported | Atomic supported |
|---|---:|---:|---:|
| All | 1,645 | 71.40% | 84.28% |
| Calendar month or four-digit year | 380 | 67.35% | 78.51% |
| Temporal including relative expressions | 465 | 68.07% | 80.05% |
| Relationship or role | 232 | 68.45% | 86.14% |
| Modality | 133 | 66.36% | 82.86% |
| Intention or aspiration | 115 | 72.48% | 85.36% |
| Negation | 18 | 51.43% | 73.33% |
| Quantity | 71 | 74.06% | 84.77% |

The archive used lexical tags on the reference propositions. Calendar and intention extend those tags with explicit regular expressions in diagnose.py. Time includes relative words and quantity excludes recognized dates. Question tags indicate any matching premise across all routes. A tagged premise can fail on an unrelated element, so these rates cannot identify which element the writer changed. In particular the small negation subgroup, the mixed result for quantity and the relatively good rate for intention do not establish a universal ranking of vulnerability.

## Reproduction and limits

From this directory run `bash run.sh`. LIFELONG_MATH defaults to ~/lifelong_math. The previous private archive must contain inputs/, screens/support_private.gz and tables/lifetime.csv. Set PYTHON_BIN to a Python 3.12 environment with NumPy 2.2.6 and tokenizers 0.21.4. The script verifies the append-only state hash chains and independently reconstructs all 3,003 question timelines from signed groups, reproducing the original traces exactly. It independently checks every premise grade against the archived screen. These are computational validations of inherited AI-reader judgments. They do not provide fresh human evidence. Intervals resample seven paired histories 20,000 times, seed 971 for baseline contrasts and 9101 for conditional opportunity. No multiplicity correction. The histories are previously exposed.

[Summary](summary.csv) · [Question timelines](states.csv) · [Question metrics](questions.csv) · [Premises](facts.csv) · [Overlap cells](overlap.csv) · [Strata](strata.csv) · [Per-history totals](counts.csv) · [Paired effects](paired.csv) · [Generation terminations](generation.csv) · [Repair opportunities](opportunity.csv) · [Question-conditional calculation](oracle.csv).

The first oracle unit test used an incomplete toy record without the first-eligible field and stopped before computing any benchmark bound. The corrected fixture and 80 random signed controls passed full enumeration. A subsequent import cleanup revealed an implicit itertools dependency. The explicit import was restored, and the resulting numerical files passed hash comparison. Measured times of the final scripts are in timing.txt and opportunity.time. No model calls or QA answers were generated by this diagnostic.
