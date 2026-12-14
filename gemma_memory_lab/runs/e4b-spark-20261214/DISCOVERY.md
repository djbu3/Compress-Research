# Which event counts? Testing Gemma when every fact is visible

**Working conclusion.** Gemma can often identify individual actions yet give the wrong final state. The size and even direction of the error depend on the operation, the answer format and which version of an event is active. The most promising intervention across these controlled tasks is to resolve revisions, ask about each action, then execute the requested transformation. A fixed risk score learned from the kind of distractor failed to transfer. A common internal mechanism has not been established.

[Predictions and sequence of decisions](MECHANISM.md) · [Closest prior work](RELATED_WORK.md) · [Natural results](RESULTS.md) · [Exact commands](NEXT.md) · [Runtime](runtime.json)

## The starting puzzle

On the reserved conversational panels, the selected methods missed 14/42 fully marked LoCoMo questions and 10/35 fully marked LongMemEval questions. In the [source audit](trace_reserved.json), a full mark means every labelled occurrence reached the reader. Some labels are incomplete, and some reference answers appear to use the reporting date. Simply conditioning on coverage cannot distinguish annotation error, misinterpretation, missed retrieval or a faulty transformation. We therefore built tasks whose complete state can be checked independently.

For a current-state query, denote by S the mapping from event and field to its latest applicable value. Let mᵢ be the indicator that record i in S meets the question's conditions. If fees are aᵢ and the opening amount is B, the remaining balance is B − Σᵢ mᵢaᵢ. For a pair of borrowed objects U, the remaining inventory is U minus the set of returned items. These equations define the tasks. We make no claim that a model internally implements either equation.

Three questions can be separated experimentally. Does changing an irrelevant fact change the answer? Can the reader directly identify the qualifying action? Can it compose the requested state from those actions? These are separate calls, so success on one does not reveal the activations of another.

## 1. The wrong answer sometimes identifies the wrong operation

On [3,264 Gemma responses](mechanism_g.json), the excess near-competitor penalty on balances compared with amount lookup was **34.0 percentage points** (95% block interval 26.4 to 41.9). Both single-event controls were perfect, 96/96 each. Among 710 near cases with correct lookup and clean subtraction there were 267 balance errors. Of these, 192 equalled subtraction of both charges, nine equalled substitution of the foil, 49 equalled leaving the balance alone and 17 were other errors.

Changing the irrelevant amount while preserving the answer tests a stronger signature. Both outputs matched double subtraction on 91/384 near pairs and 0/384 far pairs. Only two near pairs matched substitution on both trials. Keeping the same lines together improved balance accuracy by 12.4 points. Moving the target to the end had an uncertain +3.3 point effect. The simple position account is incomplete.

The signature did **not** persist unchanged. The next study removed the tension between the planned status and a line saying units were used. It also changed wording, domains, representation and the comparison task. In [256 near cases](attribution.json), only one error was a double debit and 90 gave the starting amount unchanged. The estimated interaction fell to +5.5 points (−3.5 to +14.5). Those simultaneous changes prevent attributing the difference to any one wording change.

## 2. When changing the report changes the event answer

In the [metadata swap](swap_g.json), the game records, words, numeric amounts, order and correct event answers were held fixed. We changed which game shared a filing date or a filing author with the query. On separate positive-control questions about the filing itself, the correct answer changed.

| Filing-first Gemma test | Aligned | Crossed | Loss in points, 95% interval |
|---|---:|---:|---:|
| Date, direct fee | 64/64 | 59/64 | 7.8 [1.6, 15.6] |
| Date, remaining balance | 59/64 | 39/64 | 31.3 [18.8, 43.8] |
| Reporter, direct fee | 64/64 | 61/64 | 4.7 [0.0, 10.9] |
| Reporter, remaining balance | 57/64 | 51/64 | 9.4 [−1.6, 20.3] |

All 25 date-conflict balance errors equalled subtraction of the **other** fee. The [exploratory join](attribution.json) found 57/64 cases with both direct game-fee and filing questions correct. In 20 of those 57 the balance still used the other fee. Subtracting the directly reported game fee instead gave 59/64, with 20 repairs and no losses. Putting the game first attenuated the date penalty by 20.3 points [7.8, 34.4]. Deleting the filing metadata entirely scored 33/64 on dates. Filing questions themselves were harder for reporter conflicts (38/64) than for date conflicts (62/64). Treating ownership and time as interchangeable is unjustified.

## 3. Interventions and counterexamples

| Controlled Gemma endpoint | Direct | Intermediate alternative | Per-item action decisions plus execution | Fixes / losses vs direct |
|---|---:|---:|---:|---:|
| [Two-entry balances](scope_g.json) | 360/768 | 629/768 via selected IDs, 710/768 via subtotal | 741/768 | 393 / 12 |
| [Remaining item set](setscope_g.json) | 220/640 | 218/640 via free action set | 630/640 | 412 / 2 |
| [Matched totals with zero to three charges](partition_g.json) | 196/320 | 304/320 via subtotal | 316/320 | 121 / 1 |
| [Two-item state, explicit allowed names](states_g.json) | 200/384 | 230/384 via separate state questions | 378/384 | 183 / 5 |

Each row has its own source distribution and control. No pooled percentage. Invalid intermediate and direct answers score zero. In row one 51 direct responses missed the integer syntax. An exploratory parser that accepts a trailing equation result would recover 36, far below the net improvement of 381. The scope reminder gave 345/768 and an arithmetic reminder 394/768. In row two the action parser rejected 389 replies, often because the answer named a person. The state answer was NONE in 554/640. These are real format confounds.

**Control for response type.** In the last row the same two YES/NO responses were requested for the observed actions and for the resulting states. Separate action questions gained 38.5 points [30.5, 46.6] over separate state questions. Asking for two action votes jointly yielded 312/384 versus 378/384 individually, a 17.2 point difference [12.8, 21.9]. Joint state questions scored 181/384. All binary replies parsed successfully. Output syntax alone cannot account for this difference. The predicate wording, affirmation versus residual state, and whether the final transformation is external still differ.

**Control for arithmetic.** Switching from one qualifying charge of p+q to two charges p and q preserved the opening amount, monetary values and order, and the correct final balance. Direct Gemma fell from 56/80 to 29/80. In the corresponding clean worlds it fell from 78/80 to 27/80. The hypothesized extra decline with distractors was −30.0 points [−47.5, −12.5], opposite the prediction. In 48/80 two-charge cases Gemma got every membership decision right and the final balance wrong. An account based only on distraction misses the clean failures.

## 4. Predictions that failed and one usable check

* **Before seeing outputs**, the original mismatch type gave some discrimination on fresh balances (AUC 0.662) but worsened Brier score by 0.036 [improvement interval −0.093, +0.020]. For the nonnumeric sets AUC was 0.472, Brier improvement −0.151 [−0.220, −0.082]. Both failed the frozen gate.
* **Before seeing the direct answer**, two [independent auxiliary predictions](warning_g.json) disagreed or failed on 106/768 balances. Error was 79/106 there versus 329/662 elsewhere. This captured just 19.4% of errors. The effect reversed on sets, 226/417 versus 194/223, and remained reversed after excluding invalid probes. Disagreement among auxiliaries is not a reliable general warning.
* **After generation**, comparing the typed state answer with the executed action decisions detected 184/184 errors, with 5 false alarms among 200 correct answers on the fresh 384 scenes. If the verifier V is correct, disagreement with a direct answer D is exactly the error indicator. Hence any wrong flag requires a verifier error. This bound needs no independence assumption. It says little when a verifier shares the reader's mistakes. This check requires a known inventory and exhaustive action semantics. The earlier pre-answer forecast failed.

## 5. Resolving updates changes whether decomposition helps

In a [first booking screen](revisions_g.json), switching the initial and first amended values left every final record and the within-field value frequencies unchanged. Gemma changed all 12 arrival-order totals and all 12 selected sets. Luna changed 1/12 totals and 2/12 sets and was perfect after grouping in [the same screen](revisions_luna.json). The experiment used explicit reference keys. The synthetic latest field is determined by version, independently of both the question and the model.

On [48 new Gemma histories](fold_g.json) of 12 bookings each, direct sums scored 0/48 on the arrival log, grouped log and reconciled records. Asking for an entire set and summing the associated fees scored 7, 2 and 26 respectively. Isolating each current booking scored 43/48, including 19 fixes and two losses vs the reconciled list. Keeping all current records visible while asking about one booking at a time scored 47/48. The single-record restriction was unnecessary here.

| Same 48 worlds | One list, then sum | Separate decisions, then sum | Difference |
|---|---:|---:|---:|
| Unreconciled reports | 7/48 | 1/48 | −12.5 pp |
| Latest fields per booking | 26/48 | 47/48 | +43.8 pp |

The [unreconciled binary comparison](fold_factor.json) was added after reviewing the other cells. Its only correct sum came from an incorrect set. The exact-set counts were therefore 7, 0, 26 and 47. Resolving the history changed the benefit of separate decisions by **56.25 points** on final totals [39.58, 72.92]. This is an exploratory difference of paired differences on the accuracy scale. Floor effects and familiarity with this grammar are plausible. The independent parcel challenge below tests the sign on another grammar and a different endpoint.
