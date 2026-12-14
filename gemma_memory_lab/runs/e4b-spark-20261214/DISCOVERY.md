# When does visible evidence lead to the wrong answer?

**Current assessment.** On a controlled state update, both input facts remained readable inside Gemma even when its answer was wrong. A change measured under one action could drive the answer the wrong way under another. In dialogue, swapping a late activation could transfer the next token from a better or a worse response just as readily in the clean replay subset. A promising error predictor failed a stronger check on new BEAM histories. Its apparent advantage came from predicting a lower success rate overall. [The final assessment](#campaign-decision) distinguishes the controlled result, the failed generalization and the remaining research question.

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

## 6. Can a model profile predict a failure on an unseen task?

In an independent experiment we switched from subtraction to a binary state transition. I means that the device initially has the queried property. T means that a toggle took place. For the specified two-state world, the final truth value is I XOR T. Both bits are varied independently in every block. Each question type has equally many YES and NO targets. The reader receives only the records and an ordinary question.

We calibrated on 64 locker worlds and evaluated 96 new lamp worlds per reader. For each predicted pair of bits, estimate the chance of direct error and of execution error on calibration examples only. The rule uses (errors + 1)/(trials + 2). Choose the route with lower predicted error, keeping direct on ties. Each reader has its own table. The direct answer is unavailable to the risk predictor. Both alternatives were run for every world to preserve paired comparisons.

| Reader | Initial | Toggle | Direct final | Alternate wording | Execute XOR | Learned choice | Routed to XOR |
|---|---:|---:|---:|---:|---:|---:|---:|
| [Gemma 4 E4B](operation_g.json) | 96 | 96 | 87 | 74 | 96 | 96 | 48 |
| [Qwen3.8 27B](operation_j.json) | 96 | 96 | 85 | 77 | 96 | 96 | 48 |
| [GPT-6 Luna](operation_luna.json) | 96 | 96 | 96 | 96 | 96 | 96 | 0 |

All columns are out of 96 on the same test prompts. All 800 generated answers per reader across calibration and transfer were valid. Qwen3.8 acts as an experimental reader only on these exact synthetic tasks. All conversational judgements use a separate model from the answering role. The Qwen3 4B reader is a different model. Its [failed strict-format transfer](mechanism_r.json) precludes drawing a similar conclusion about its computation.

**What the algebra predicts.** Let e₁ and e₂ indicate errors on the separately elicited input bits. When both parse, the executed state is wrong precisely if one bit is wrong. Its error frequency is p₁ + p₂ − 2 Pr(e₁=e₂=1), which is at most p₁ + p₂. Independence would replace the joint probability by p₁p₂. With perfect component answers on this transfer both forecasts are zero. That agrees with execution. Direct generation exceeded the sum of the separate component errors by 9.38 points [5.21, 14.58] for Gemma and 11.46 points [6.25, 17.71] for Qwen. This rules out a behavioral explanation in which the direct answer always executes the same two independently observed answers. It cannot distinguish an internal lookup changing with the question from a faulty state update. The zero-error inputs also make this a weak test of independence.

**Prediction versus choice.** The rule fixed 9/96 Gemma and 11/96 Qwen answers, losing none, and changed nothing for Luna. Executing unconditionally matched the rule for all readers. Gemma's risk ranking reached AUC 0.883 but Brier improvement was 0.013 [−0.002, 0.030]. Qwen reached AUC 0.872 with improvement 0.021 [−0.004, 0.047]. Neither cleared the calibration gate. AUC is undefined on perfect Luna answers. Its separate cell forecasts were worse than pooled calibration by 0.00286 due to smoothing.

**Rival explanations.** Gemma answered YES on 55/96 direct questions and Qwen on 37/96, against 48 true answers. Rewording flipped 13 Gemma and 14 Qwen answers. Both gave the same answer to opposite questions on some worlds (6 and 19 respectively). Adding a second owner changed direct error by −2.08 points [−12.5, 8.33] for Gemma and +18.75 [10.42, 27.08] for Qwen. The two-owner manipulation adds a conflicting record as well as a second entity. It is not a pure binding intervention. The toggle penalty was +14.58 points for each model. But Gemma missed eight of 24 initially-on toggles and none of the initially-off toggles, while Qwen missed zero and nine respectively. This motivated a separate reversal of the predicate.

## 7. Does supervising the operation beat changing the harness?

[Training parameters, hashes and exact comparisons](pair_training.json) · [Source generator](../../spark_e4b/pair_sources.py) · [Objective](../../spark_e4b/pair_train.py)

Train on 512 generated binary examples. Change the output weights for YES and NO by equal and opposite vectors, leaving the transformer frozen. Compare standard binary cross-entropy (CE) against CE plus the mean squared deviation of complementary YES probabilities from a sum of one. Identical prompts and hidden features for every head. Ties fail. This experiment compares restricted binary roles using Transformers. It does not score open generation.

| Exact match on both items | Base state | CE state | Paired state | Untrained action plus complement |
|---|---:|---:|---:|---:|
| Fresh loans and lessons | 115/192 | 180/192 | 179/192 | **187/192** |
| New forms and lamps | 96/192 | 115/192 | 115/192 | **174/192** |

CE repaired 68 and regressed three fresh scenes. On the new domains it repaired 42 and regressed 23, +9.90 points [2.60, 17.19]. Both trained heads had zero ties on both panels. They made identical exact state decisions in the changed domains as measured by correctness. The additional consistency term failed its test. The CE action score also dropped from 174 to 169 there, with five losses and zero fixes. Neither update qualifies for deployment. Both trained files remain private under pair/ in the study directory. The file hashes in the report were verified on the Spark.

## 8. The natural inventory is a separate inference problem

On [81 conversational count questions](counts_g.json) the original reader scored 4/19 on LoCoMo and 28/62 on LongMemEval. Direct number elicitation gave 3/19 and 31/62. Counting a JSON list gave 0/19 and 2/62, including ten and four failed slots respectively. [A second inventory method](review.json) proposed 202 candidate entries from the same records. Counting lines gave 4/19 and 9/62. Verifying each candidate reduced those scores to 2/19 and 7/62. The latter comparison fixed three and lost seven overall. The [auxiliary disagreement warning](counts_warning_g.json) also failed to rank the direct errors, with AUC 0.333 and 0.389 respectively.

There is a deterministic limitation. If a system proposes K distinct lines and can only select or reject each, any count it computes is at most K. A known numeric reference larger than K rules out success, regardless of verifier training. [The offline bound](count_bounds.json) applies to 33/45 LongMemEval nonempty inventories with bare integer references, including 20 of the 26 with complete marked evidence. It also applies to 2/3 LoCoMo cases with this reference format. A small inventory can reflect missing events, a line describing several units, a summary quantity or a different unit of analysis. The inequality cannot distinguish these possibilities. It does explain why nearly perfect binary performance with a supplied inventory need not transfer.

## 9. An inventory counterexample with the decisions held fixed

Every chat contains six delivery opportunities, including some non-qualifying ones. Form the registry before assigning completion, speaker and quantity. Cross explicit and elliptical second messages with a repeated description of one delivery. Every reader sees every line. It estimates the contribution at all nine possible date–depot pairs, including three absent combinations. The experimental selectors take different subsets of **one common table**. The verified registry is used only after inference. The source-based parser tracks the latest explicit date. The alternative day subtotal uses a different question and skips enumeration entirely.

| Reader and histories | Direct | Verified keys | Generated keys | Source-derived keys | Daily totals |
|---|---:|---:|---:|---:|---:|
| [Gemma, all 128](discovery_g.json) | 45 | 28 | 28 | 28 | 45 |
| Gemma, first 32 | 14 | 11 | 11 | 11 | 16 |
| [Luna, same 32](discovery_luna.json) | 29 | 27 | 29 | 27 | 28 |

Gemma emitted the **entire correct registry 128/128**. All selectors were identical. Compared with direct answers, they fixed 15 and broke 32. Daily subtotals fixed 26 and broke 26. Gemma estimated the correct weight for 578/768 opportunities, with a perfect vector on 21/128 histories. Seven more totals came out right despite component errors. Among misses 87 overshot and 13 undershot. Neither ellipsis nor repetition forced a key omission here. They could still disturb the meaning assigned to an already discovered key.

Luna emitted the exact registry on 10/32. All 22 missing keys came from 32 plans. It retained all 112 positive and 48 other-person entries. Omitting plans actually protected it from two erroneous positive contributions. Luna got 187/192 weights right. This is a direct falsification of a mechanism in which greater unfiltered recall must improve the answer.

For a true finite set E with weights w, take w = 0 outside E. If D is the detected set with estimated weights v, the exact signed error is

**Σ over D of (v − w) minus Σ over E ∖ D of w**.

On adding an entry with predicted weight a to an estimate with signed error e, squared error changes by 2ea + a². Even a valid missing item can hurt a total already too large. For exact-match scoring a change helps precisely when e ≠ 0 and a = −e. This is accounting. The empirical question is which component dominates when queries or representations change.

## 10. Which information does a single decision need?

In [128 new Gemma chats](factors_g.json), asking separately about action and quantity gave 42 correct sums versus 30 from joint decisions (+25, −13), and 41 direct (+29, −28). Both intervals include zero. Asking for all mentions incurred 18 invalid inventories versus one with the original wording. In [16 new single-unit Luna chats](factors_luna.json), the explicit mention instruction raised complete inventories from 5 to 16 by recovering 11 omitted plans. Both yielded 14 correct sums with the same separated decisions. Direct scored 15 and joint decisions 9. Wording changed the apparent discovery deficit without changing success.

The [independent scope intervention](localize_g.json) kept each contribution question fixed across 96 new chats in 24 blocks. Direct and full-view sums each scored 28/96 (+20, −20). Showing just one delivery gave 38 (+31, −21). Showing all messages for its date gave **58 (+42, −12)**, +31.25 points [14.58, 46.88] against direct. Versus full context the date view fixed 40 and lost ten. Full, one-delivery and date views spuriously included 94, 98 and 61 disqualified entries and missed 30, zero and zero positive entries. The date method scored 44/48 on explicit stories but 14/48 when the second event depended on prior dialogue. These views also add a date heading and may reorder repeated statements.

A [prospective prediction](residuals.json) fitted full-view signed error distributions on the first experiment, conditioned on ellipsis, repetition and quantity format. Treating six errors as independent and requiring each to vanish predicted 17.3 successes on the new 96 versus 28 observed. Allowing cancellations by convolution predicted 21.0. Brier improvements over constant calibration were −0.00758 and +0.00400 [−0.00002, +0.00817] respectively. Neither passed the gate. This is evidence against using the fitted profiles as a reliable predictor.

## 11. What survived outside the generator?

* On 62 LongMemEval questions, [allowing multiple units per proposed item](natural_units.json) lifted 9/62 to 28/62 (+20, −1). It tied direct (+11, −11). Both scored 4/19 on LoCoMo. On [new unit wording](natural_extra.json) direct and weighted both scored 3/8 on LoCoMo and scored 10/14 versus 4/14 on LongMemEval (one invalid weighted case). The successful repair of line counting did not transfer.
* [The original turn-level parser](natural_witness.json) rejected 113 of 654 decisions. The [sensitivity analysis](natural_spelled.json) also accepted the word zero, recovering all of them. Gemma picked 171 slots, the lexical method picked 392, and all 654 were available for exhaustive execution. Each method scored **18/62**. Numbering the records and answering directly gave 31/62 (+5, −2 against 28). Exhaustive visible records are not a verified semantic inventory.
* [One turn per decision](natural_local.json) yielded 17/62. [Real session boundaries](natural_session.json) yielded 18/62, with two failures, versus 16/62 for equally many random neighbors with one failure. The session arm fixed four and regressed two on complete pairs against random, but fixed five and regressed five against all-context. Against numbered direct it fixed nine and lost 21 on complete pairs. The dramatic date result did not repeat.
* The [offline annotation join](witness_audit.json) found 26 fully covered cases with integer references. Among the 23 where Gemma selected every marked turn it still missed 16. Across all 26 there were 8 exact sums, 2 low and 16 high. Restricting the same votes to annotations offline would repair seven and lose none. Among 19 partially covered integer cases it would instead lose five with no repairs. Marks are neither exhaustive truth nor an available selector.
* The [trained binary heads](natural_heads.json) each changed 10/202 decisions. On LoCoMo the original two-logit head scored 2/19 and both trained heads 1/19. On LongMemEval they scored 7/62, 7/62 and 6/62 for original, CE and paired respectively. Zero repairs against the untrained head. All outputs were valid. The two-logit experiment cannot infer improvements to an unrestricted generative model.

## 12. Two further opportunities to disprove a universal mechanism

[Parcel transfer](parcel_g.json) changed the domain, surface form and output to an exact set. For 48 histories, list versus separate decisions scored 3 vs 7 on raw updates, 7 vs 16 when current and obsolete notices were marked and 14 vs 42 on current records alone. The interaction was +50 points [31.25, 68.75]. The predicted literal sign reversal failed. The list parser failed once on full and twice on current histories. [Luna](parcel_luna.json) scored 8/8 throughout the smaller screen. These experiments assume a reliable revision key and version ordering. Incorrect folding would destroy valid coexisting events.

The [Gemma predicate reversal](polarity_g.json) also broke the learned risk profile. When asked about the opposite property, the reader's own predicate-aligned forecast gave AUC 0.222 and a Brier loss of 0.02679 relative to pooled calibration. Direct and routed answers both scored 230/256 compared with 256/256 by unconditional execution. The same test on [Qwen3.8](polarity_j.json) yielded AUC 0.860, a Brier gain of 0.02087 [0.00655, 0.03648] and improvements over physical direction and the other reader's rates. Direct scored 225/256, routed and unconditional both 255/256. Qwen replied NO to both opposites in 60/256 worlds, Gemma in 20/256. Physical direction alone and a common response bias both fail as general accounts.

[Conversational transfer](natural_ops.json) required Gemma to identify the operands. On elapsed-day questions in LongMemEval, direct scored 20/33, joint date extraction and subtraction 18, separate extraction 14 and executing only on agreement 19. Both unconstrained date pipelines had two invalid cases. The one LoCoMo day question failed everywhere. On current-state wording, replacing sources with Gemma's action history moved 10/14 to 8/14 on LoCoMo and 6/21 to 7/21 on LongMemEval. Across both task families the automatic arm scored 8/15 and 21/54 compared with 10/15 and 26/54 direct. These are text-selected subsets with reused sources.

## 13. Three relations on exactly the same source

Six people exchange pins over four or nine dated meetings. Each person trades once per meeting, so name frequency is balanced. The latest partner, previous partner and name now on the pin are always distinct. Each question requests one name. The archives are displayed chronologically C, with the latest session moved to the front A, or in the reverse order of A, called B. B ends with the latest meeting and begins with the previous one.

| Reader | Asked for | C | A | B | Errors in C caught by A/B disagreement |
|---|---|---:|---:|---:|---:|
| [Gemma](exchange_g.json) | Latest partner | 35/64 | 8/64 | 54/64 | 26/29 |
| Gemma | Previous partner | 19/64 | 33/64 | 13/64 | 33/45 |
| Gemma | Current pin | 12/64 | 11/64 | 13/64 | 39/52 |
| [Luna](exchange_luna.json) | Latest partner | 14/16 | 15/16 | 15/16 | 0/2 |
| Luna | Previous partner | 16/16 | 16/16 | 16/16 | 0/0 |
| Luna | Current pin | 11/16 | 14/16 | 14/16 | 1/5 |

On the same first 16 histories Gemma's chronological scores were 7, 6 and 5. All 768 Gemma and 192 Luna outputs parsed. Gemma's B-minus-A gain was +71.88 points [60.94, 82.81] for the latest partner, **−31.25** [−46.88, −15.63] for the previous one and +3.13 [−9.38, 15.63] for the pin. On the previous-partner question it supplied the most recent partner in 27/45 chronological errors. Despite high recall, A/B disagreement yielded AUCs of only 0.577, 0.525 and 0.583. It also flags many correct responses.

**Correction to the registered control.** The system instruction says that only reported trades occurred. The restricted archive S shows just one meeting. Under that premise the last partner's name is now the correct pin, and the earlier partner is undefined. The original proposal to require abstention on both would be wrong. The JSON retains matches against the full history under `only`, and separately scores the restricted premise under `correct_only_as_seen`. Under that premise Gemma scored 63, 27 and 8 out of 64. Luna scored 16, 13 and 16 out of 16. We do not interpret A/S as a clean reduction in available evidence on an unchanged world. This motivated a new uncertainty experiment.

## 14. Can two readings predict a third one on real conversations?

These [240 new question IDs](../../spark_e4b/transport_ids.json) were selected before model evaluation. We removed explicit quantity cues, not every possible numerical answer. Across benchmarks 96 questions matched time cues, 83 other detail, 33 identity or place and 28 reason or advice. These are imperfect descriptions of the wording. All 960 answers were generated successfully. One of 672 unique judgement requests produced an invalid verdict. All panels retain that failure.

[Source audit](transport_overlap.json) independently reconstructed all inputs. Fit on 40 questions per benchmark, evaluate on 80 others. LoCoMo used four conversations for fitting and the other six for testing, with no shared normalized full-session text. LongMemEval had one connected history group, 163 session texts common to the two full banks and five shared in the actual views. Five test questions touched those shared views. Both benchmarks have prior exposure from earlier work. This split tests these predictors only.

| View or policy | LoCoMo | Fix / loss vs C | LongMemEval | Fix / loss vs C |
|---|---:|---:|---:|---:|
| C, chronological | 37/80 | 0 / 0 | 36/80 | 0 / 0 |
| A, best scoring session first | 38/80 | 3 / 2 | 35/80 | 1 / 2 |
| B, reverse of A | 38/80 | 4 / 3, one invalid verdict | 37/80 | 3 / 2 |
| S, best session alone | 22/80 | 2 / 17 | 33/80 | 5 / 8 |
| Take A when A and B agree, else C | 39/80 | 3 / 1 | 35/80 | 0 / 1 |
| Take S on A/B disagreement, else C | 37/80 | 0 / 0 | 35/80 | 1 / 2 |

[Pre-answer predictions](transport_scores.json) use the auxiliary responses without looking at C. Their continuous word disagreement gave AUC 0.621 and 0.591 on LoCoMo and LongMemEval. The fixed warning flagged 7 and 17 questions, catching only 6/43 and 12/44 errors. Calibrating on that warning improved Brier score over a constant by 0.00074 [−0.01493, 0.01387] and 0.00642 respectively. Against the restriction warning it changed Brier performance by −0.00232 and +0.00070. Comparing A to S yielded higher continuous AUC, 0.640 and 0.702. The primary superiority claim failed. The two-answer gain from using A on agreement has a LoCoMo interval touching zero and reversed direction on LongMemEval.

**Offline attribution.** Among questions with every mark shown in C, group by whether S retained all of those marks. On LoCoMo where it did, S and C both scored 21/35 with two changes each way. Where it did not, C scored 12/21 and S scored 0/21. On LongMemEval the analogous scores were 24/28 C and 25/28 S, then 9/22 C and 6/22 S. This latter group includes three S repairs and six regressions. Some questions need another session simply because the highest-ranked one missed the correct source. Calling all of them multi-hop would be unjustified. A/B disagreement fell to AUC 0.481 and 0.470 in these two groups. Stable errors survive permuting evidence. Marks were used only after generating all answers.

**Source position check.** After seeing the aggregate scores, we [fixed](MECHANISM.md) a test of source words. Rank a session from −1 at the front to +1 at the end. Score each answer by the mean rank of its non-question words unique to a single displayed session, or zero without matches. Average A and B after reversing positions. A fixed set of copied words contributes exactly zero. This is a lexical measure, not a proof of attribution. [LoCoMo](source_position.json) averaged +0.0233 [0.0015, 0.0458] on this scale. Restrict to the 61/80 pairs with matches on both sides and the effect falls to +0.0092 [−0.0085, 0.0336]. LongMemEval gave −0.0057 on 80 questions and +0.0354 on the 52 matched pairs. No stable cross-benchmark shift toward the end emerges. The controlled trade effect does not warrant a general claim of a position-based memory policy.

## 15. Which uncertain event changes the answer?

The [new paired histories](../../spark_e4b/pivotal.py) contain one uncertain exchange in the penultimate round. The subject then trades with a known partner in the final round. If the earlier uncertain exchange involved the **subject**, it can change their previous partner but the pin now held came from someone else. If the uncertain exchange involved the **final partner**, the reverse holds. This gives a prediction for each gap while holding the other trades and question fixed.

For these histories the answer is identified by the partial record if and only if the question has the same answer in both possible completions. The resulting uncertainty contrast is the difference in UNKNOWN frequency between direct and remote gaps on previous-partner questions minus that difference on pin questions. It ranges from −2 to +2. The ideal response is +2. This is a test of task semantics. Correctly predicting when to abstain does not guarantee that the remaining answers are correct.

| Reader | Uncertain cases correct | Definite cases correct | Combined | Answer each completion then compare | Uncertainty contrast |
|---|---:|---:|---:|---:|---:|
| [Luna, 12 archives](pivotal_luna.json) | 24/24 | 40/48 | 64/72 | 64/72 (+7, −7) | +2.00 |
| [Gemma, 48 archives](pivotal_g.json) | 11/96 | 23/192 | 34/288 | 29/288 (+5, −10) | +0.021 |
| [Gemma restricted choices](pivotal_finite.json) | 17/96 | 29/192 | 46/288 | 49/288 (+17, −14) | 0.00 |

Luna missed seven direct answers despite answering both completions correctly. It answered UNKNOWN on one of 48 definite cases. This is a small screen. Gemma's open responses failed syntax on 314/864 prompts, 105 in the 288 gap cases. The two-completion strategy failed on 111/288 for open Gemma, 2/288 for restricted Gemma and 0/72 for Luna. UNKNOWN on a complete input cannot determine an equality. The ledger charges it as an incomplete pair.

**Control for the response language.** In 246 of 314 open failures Gemma began with the beginning of a deliberation, the letters Let followed by an apostrophe. The restricted role uses a fixed global vocabulary of 16 names and UNKNOWN, independent of the actual six guests. The 17 initial tokens are all distinct under the pinned tokenizer. Maximal legal first-token logit therefore determines the greedy path through the response tree. This test uses Transformers and the original output rows. No generation failures or ties, and zero absent-name choices. Against open responses it repaired 41 and lost two over all 864 inputs, including 36 repairs among 314 invalid replies. Only 147/864 were correct even with this restriction. For the pin question the restricted reader chose UNKNOWN for **17/48 in each condition**. For the previous-partner question it did so zero times in each condition. Its contrast interval was [−0.125, +0.125]. Format failure explains only part of this result.

The separate presentation effect also failed to replicate strongly under the new wording and smaller position swap. On complete records the last-two-round swap changed ordinary Gemma from 11/48 to 10/48 on latest partner, and 6/48 to 6/48 on previous partner. The interaction was +2.08 points [−12.50, 16.67]. Only three latest and one previous query made the literal predicted name switch. Even restricted to the name vocabulary the interaction remained +2.08 points [−12.50, 18.75]. These two studies changed instructions, samples and permutation. They cannot isolate which difference caused the failure to generalize.

## 16. Can a model trained to recognize correctness choose a better response?

We froze an output-only role trained on 80 calibration questions, using the original answer grades as supervision. It sees each question plus one proposed answer without the underlying archive. Compare the original YES/NO rows, a question-only update, a binary cross-entropy update (CE), a within-question pairwise ranking update and choosing the shorter answer. All updates leave the backbone unchanged. [File hashes and scores](readout_scores.json) · [Loss](../../spark_e4b/readout_train.py).

Two kinds of discrimination are easy to confuse. The pooled AUC compares every correct answer with every error. On LoCoMo only 85/24,975 such pairs refer to the same question, and on LongMemEval only 53/25,239. All other pairs can reflect question difficulty. A score constant inside a question gives exactly half-credit on every within-question pair. We report the average pair win rate across questions admitting both a correct and a wrong response. Every question remains in top-choice accuracy. We count failed answers or verdicts as zero and flag affected selections.

| Test and selector | Pooled AUC | Within-question win rate | Top choice | Fix / loss vs C |
|---|---:|---:|---:|---:|
| LoCoMo base | .288 | .269 | 25/80 | 4 / 16 |
| LoCoMo question only | .539 | .500 | 37/80 | 0 / 0 |
| LoCoMo CE | .753 | .679 | 36/80 | 1 / 2 |
| LoCoMo ranking | .728 | .765 | 38/80 | 3 / 2, one ungraded |
| LoCoMo shorter | .529 | .515 | 32/80 | 1 / 6 |
| LongMemEval base | .369 | .417 | 33/80 | 2 / 5 |
| LongMemEval question only | .660 | .500 | 36/80 | 0 / 0 |
| LongMemEval CE | .882 | .813 | 41/80 | 6 / 1 |
| LongMemEval ranking | .772 | .568 | 36/80 | 2 / 2 |
| LongMemEval shorter | .587 | .646 | 37/80 | 6 / 5 |

Only 27 LoCoMo and 16 LongMemEval questions offered any discrimination. The best an oracle choosing among these four readings could do is 44/80 and 43/80 respectively. No selection rule can fix a question where all four fail. For LoCoMo, ranking improved within-question win rate over CE by .086 [.012, .222]. For LongMemEval it was .245 worse. The source groups and grades do not support deploying this ranking loss.

**Verdict sensitivity.** Across 448 distinct test inputs, 32 had both verdicts and one had a missing vote plus a split. Retain that failure. [Repeating the test grades](transport_repeat.json) moved chronological accuracy to 40/80 and 38/80 and agreement routing to 38/80 and 36/80. The apparent LoCoMo routing gain reversed. With [unchanged readouts](readout_repeat.json) CE scored 41/80 (+2, −1) and 42/80 (+5, −1). Ranking gave 41/80 with one failed judgement and 37/80. The interval for the within-question ranking advantage on LoCoMo now includes zero. The LongMemEval CE result justified a more difficult transfer to different candidate-generation methods. It does not demonstrate that the head can verify personal facts without evidence.

## 17. What could another selector actually fix?

The [offline source and outcome audit](transport_opportunities.json) compares outcomes on exactly the same question across presentations. Write Cᵢ for whether the chronological answer got credit, and Uᵢ for whether any option got credit. If a selector only chooses among those responses, its score on question i cannot exceed Uᵢ. The largest available gain is the average of Uᵢ − Cᵢ. This is an upper bound under the recorded grades, never an attainable answer method. Every missing verdict still contributes zero.

In the primary test, only **7/43 LoCoMo and 7/44 LongMemEval** chronological errors had a credited alternative. All four readings missed 36 and 37 questions respectively. Of those, 17 and 13 had all marked evidence in the full view. A lexical refusal screen flagged 12 and 28 chronological answers, with **12 and 26** of those failing under every view. Choosing the first response without such a phrase gave 37/80 and 37/80. That rule fixed only one LongMemEval answer, whereas the CE head fixed six. Surface refusal alone is an inadequate explanation. These counts use a simple string detector, not human refusal labels.

An offline join of the task labels found 11 LongMemEval preference questions, including seven with full marks. No answer from any of the four readings earned credit on these 11 questions. In contrast, the same chronological reader scored 13/15 for user facts and 10/11 for assistant facts in single-session tasks. A general policy of extracting an existing answer can be mismatched to a request for new advice. We tested this diagnosis on new questions and tried to falsify the role of genuine source information.

### Two failures of interpretation to rule out

In a [calendar audit](date_validity.json), four previously evaluated questions had a weekday-before-date reference. Two generated dates matched the unique preceding weekday and two were wrong. All four were rejected. Holding the question and reference fixed in separate evaluator-only controls, the judge accepted the verbatim reference 4/4, an equivalent ISO date 0/4, a written date 0/4 and that written date with weekday 2/4. It rejected all 12 anchor and adjacent-day distractors. The four questions were identified after two apparent false negatives. This establishes a failure mode, not its population prevalence. None of the original grades were changed.

In a [separate assessment](preference_transport.json) the original independent model saw the preference as one criterion to satisfy, instead of a reference answer to match. Only 1/11 chronological answers received full credit. Among other views one reverse-order reply received partial credit. Thus the poor result is not explained by a literal-match judge alone. A criterion-based language model is still not an independent human rater.

## 18. A controlled intervention derived from those natural failures

Before generating the next 160 answers per instruction, [freeze 40 wording cues and 40 source-matched controls per benchmark](../../spark_e4b/intent.py). Match word count as closely as possible without replacement. No earlier question ID repeats. Both instructions see the same records. The new one explicitly permits a reasoned suggestion or inference using remembered circumstances while requiring factual claims to be supported. Cross both instructions with complete removal of the records. Use the public wording cue as a third, deterministic policy that switches instructions only on cue questions. Cue words include first-person openings, so this does not perfectly identify the desired operation.

| Primary independent grades | LoCoMo cues | LoCoMo controls | LongMemEval cues | LongMemEval controls |
|---|---:|---:|---:|---:|
| Recall | 15/40 | 20/40 | 24/40 | 13/40 |
| Apply | 17/40 | 20/40 | 28/40 | 15/40 |
| Apply repairs / losses | 2 / 0 | 1 / 1 | 4 / 0 | 5 / 3 |
| Recall without records | 0/40 | 0/40 | 0/40 | 0/40 |
| Apply without records | 0/40 | 0/40 | 0/40 | 1/40 |

[All 640 responses](intent_scores.json) were valid. All 616 distinct grades were valid. The gain on cues minus the gain on controls was +5 points on both panels. The LoCoMo source interval was [0, 10]. LongMemEval provided only one source group. Subtracting that same contrast without records gave +5 and +7.5 points. The source-free controls make a generic response without memory a poor explanation for overall success. They do not isolate the causal effect of a particular remembered preference.

The [three-vote check](intent_repeat.json) had splits on 16/616 distinct inputs. The wording rule retained the best observed tradeoff on LoCoMo, 37/80 (+2, −0) under initial grading and 39/80 (+3, −0) under majority. Always applying the instruction yielded 37/80 (+3, −1) and 36/80 (+3, −3). On LongMemEval always applying scored **43/80** against **37/80** in both passes, with nine repairs and three losses initially and eight repairs and two losses under majority. The wording rule reached 41/80 (+4, −0) both times. These selected subsets and repeated judgements cannot upgrade the original reserved scores.

**The proposed mechanism failed its strongest check.** [Offline attribution](intent_opportunities.json) showed just one of nine LongMemEval repairs on a preference question. Among ten preference questions the primary result moved from zero to one. An [independent criterion check](preference_intent.json) gave zero full or partial credit to both methods on all ten. The mismatched-criterion control had one invalid grade for the application arm. Just one of nine gains followed a detected refusal. The measured gain therefore does not establish preference application. Some changes instead concerned recalled facts, temporal inference, summarization and how much of the answer was explicitly stated. A direct source intervention on those individual facts would be needed to distinguish them.

**The proposed selector also failed to transfer.** Without updating either head, score the two responses with records per question. The candidate sets permit at most 38/80 and 46/80 under initial grades. CE scored 36/80 (+2, −1) and 37/80 (+1, −1). Ranking scored 36/80 (+2, −1) and 41/80 (+5, −1). Under majority those scores became 35 and 37 for CE and 35 and 41 for ranking. A promising verifier trained on changes of order could not consistently choose between different uses of memory. This shift is a harder and more informative test than rerunning the original panel.

## 19. Which information is present at Gemma’s answer position?

![Operand readout stays accurate as the effect of an initial-state change reverses between actions](layers.svg)

Use [the registered sites and targets](MECHANISM.md) on the frozen E4B. Reconstruct every tokenized chat from the earlier vLLM run and verify the token hashes. Take the residual at the last prompt position after each of nine decoder blocks, before any answer token. Fit three linear ridge readouts on 320 locker and lamp prompts. Evaluate on 512 valve and switch prompts, crossing state, action, predicate and interference. The prompts ask just for the final state. I denotes whether the **queried** condition held initially, T whether the action toggled the state. Y denotes whether the condition holds now. These worlds have the known rule Y = I XOR T.

The original vLLM reader answered 477/512. [The new Transformers forward](latent_semantic.json) agreed on 511/512 and scored **478/512**. Its unrestricted top token was always YES or NO and always agreed with the two-row margin. Use those 34 errors for all within-forward analyses. The one implementation difference remains visible. These are controlled truth-table questions.

| Decoder layer | I /512 | T /512 | Both /512 | Direct probe of Y /512 | Both on reader errors /34 | Y on reader errors /34 | Mean contrast cosine |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 256 | 256 | 128 | 257 | 25 | 9 | .077 |
| 6 | 345 | 405 | 272 | 256 | 18 | 9 | .649 |
| 12 | 358 | 378 | 264 | 255 | 20 | 9 | .673 |
| 18 | 473 | 464 | 427 | 276 | 30 | 12 | .778 |
| 24 | 494 | 512 | 494 | 471 | 34 | 23 | .278 |
| **30** | **512** | **512** | **512** | **500** | **34** | **23** | **−.288** |
| 36 | 505 | 512 | 505 | 492 | 27 | 17 | −.585 |
| 40 | 503 | 512 | 503 | 492 | 25 | 17 | −.532 |
| 42 | 499 | 512 | 499 | 485 | 21 | 11 | −.540 |

**Two separable outcomes.** At the registered layer 30, an explicit XOR of the decoded operands gave 512/512 (+34, −0), a 6.64 point gain [4.69, 8.59] resampling all 64 blocks. A direct linear readout of Y gave 500/512 (+23, −1), a 4.30 point gain [2.54, 6.25]. This demonstrates a working hybrid on this grammar. It ties the earlier method of asking two separate questions and applying XOR. The shared wording and explicit transition rule make this an unusually favorable setting for both.

All 34 errors were compatible with accessible operands. Eleven still lacked a correct prediction from this final-state probe. On the other 23 even that probe was right. That partition describes these readouts. It cannot identify eleven composition failures or 23 output failures at the level of individual circuits. An external decoder can exploit correlations the reader never uses. The concentration of 25/34 correct operand pairs at layer 1 despite chance marginal accuracy illustrates how a conditional error subset alone can mislead.

As a secondary error ranking, use the probability a probe assigns to the reader's chosen sign. Agreement with the direct final-state probe gave AUC .999 versus .867 from absolute YES/NO margin. Using the product formula p(I)+p(T)−2p(I)p(T) gave 1.000. This is a ranking statistic. Independence of the probe probabilities and their calibration are unverified. Neither asks whether this scheme recognizes the operation in free-form dialogue.

### A signed prediction that can fail

Let h(i,t) be the normalized residual conditional on initial bit i and action t. In each quartet define dₜ = h(1,t) − h(0,t). Additive encoding of the input gives parallel contrasts. If the only change is the output of XOR, the contrasts are opposites. More generally set a = (d₀ + d₁)/2 and b = (d₀ − d₁)/2. Then d₀ · d₁ = ‖a‖² − ‖b‖² exactly. The sign compares the energy in the shared change with that in the action-dependent change. It does not identify the represented concept. The same relation holds when reversing the question in a whole quartet.

The cosine was positive for **128/128** quartets at layer 18, **104/128** at 24, **10/128** at 30 and **6/128** at 36. The switch happened while both input bits were still decodable. To test its effect on generation, edit the unnormalized residual of just the last prompt token, using only the 32 single-device blocks. In these blocks changing one initial state leaves the rest of the world fixed. A matched edit substitutes the residual from the opposite initial state with the same action. A transported edit adds that difference measured under the other action. The rotation permutes the coordinates of the latter by 713, preserving its norm.

| Layer and edit | Target margin increased /256 | Mean signed change | Correct counterfactual /256 | Correct flips /240 |
|---|---:|---:|---:|---:|
| 12 matched | 132 | +.012 | 16 | 0 |
| 12 transported | 149 | +.016 | 16 | 0 |
| 12 rotation | 115 | +.058 | 16 | 0 |
| 24 matched | 221 | +1.066 | 21 | 5 |
| 24 transported | 83 | −.486 | 14 | 0 |
| 24 rotation | 123 | −.054 | 16 | 0 |
| 36 matched | 256 | +16.833 | 240 | 224 |
| 36 transported | 8 | −10.264 | 0 | 0 |
| 36 rotation | 91 | −.653 | 15 | 0 |

Unpatched accuracy was 240/256 with no ties or repacking differences. Because the target inverts, the other 16 already favored the counterfactual. Count only newly correct flips among the 240 originally correct in the last column. At layer 36 the matched advantage over the transported edit was +93.75 points [91.80, 96.09] resampling whole blocks. The transported edit fell 5.86 points below rotation [−7.81, −3.91]. Every one of its 16 flips went **away** from the intended answer. It effectively strengthened the factual answer here. The direct swap transported the donor's whole state, including any already-formed response. Adding a difference can go off distribution. Earlier near-null flips can arise from subsequent layers reading the original prompt again. This establishes conditional influence, with no evidence yet for a portable edit that writes a fact.

## 20. Does the same approach predict failures in conversations?

Fit the precommitted ridge on the 80 calibration questions and predict credit for the actual archived answers. Use no generated text as a feature. Compute one trajectory through depth per prompt, with normalized states and a chord from the first to the last sampled layer. This cannot measure the progression of generated reasoning steps. A successful probability forecast might simply encode the difficulty of the question or the tendency to decline.

Each row has 80 test questions and zero failed grades for the conditions shown. Chronology uses the transport test split. Recall and apply share the new intent questions. The second and third rows within each benchmark are paired. Entries are Brier error, then AUC. **Lower error and higher AUC are better.** The question-only column uses a separately trained layer-30 probe with no records and the same 80 supervision labels. The geometry column has six statistics of displacement and direction. Top probability is for the first unrestricted output token, calibrated on the same fit data.

| Dataset and prompt | Correct | Top probability | Entropy | Question only | Geometry | Layer 30 |
|---|---:|---:|---:|---:|---:|---:|
| LoCoMo chronological | 37 | .250 / .613 | .249 / .637 | .238 / .637 | .243 / .659 | **.200 / .713** |
| LoCoMo recall | 35 | .237 / .688 | .233 / .691 | .227 / .702 | .217 / .702 | **.161 / .852** |
| LoCoMo apply | 37 | .256 / .644 | .267 / .645 | .234 / .712 | .271 / .635 | **.185 / .796** |
| LongMemEval chronological | 36 | .239 / .629 | .229 / .661 | .211 / .744 | .201 / .718 | **.136 / .884** |
| LongMemEval recall | 37 | .214 / .755 | .187 / .810 | .182 / .805 | .191 / .782 | **.158 / .866** |
| LongMemEval apply | 43 | .229 / .718 | .215 / .754 | .190 / .849 | .162 / .827 | **.140 / .893** |

[Primary forecasts](latent_natural.json) · [Repeated votes](latent_repeat.json) · [Stronger ablations and conditional rankings](context_scores.json). The pooled fit alone gave .256 and .258 Brier on chronological answers. Layer 30 improved on top probability by .050 [ .033, .065 ] on six LoCoMo histories and .103 on LongMemEval. Its advantage over the no-record version was .038 [ .007, .073 ] and .075. LongMemEval has a single connected source group throughout. On LoCoMo, the geometry-only gain over confidence was .007 [−.032, .038] and reversed on application questions. This favors the content of a learned representation over this summary of its path.

The earlier order and restriction warnings had Brier .255 and .253 on LoCoMo, .251 and .251 on LongMemEval. The separately supervised post-answer CE head, which sees the proposed response, had Brier .277 and .170. The chapter 19 probe recovers known semantic bits. The probe here only predicts whether the grader will give credit. A good score does not reveal which events are represented internally.

**A rival survives.** Within categories alone, layer-30 AUC for chronological answers was .629 and .796. Removing replies detected by the fixed refusal screen left 68 and 52 cases, with AUC .602 and .710. The no-record classifier actually ranked these subsets better at .661 and .719. Refusals, broad task difficulty, history-dependent information and the evaluator can all contribute. Using an outcome-dependent slice as a production feature would be invalid.

### Why a good forecast can fail as a memory policy

Choose the alternative when the predicted probability is strictly higher. The two instructions change the requested use of the same records. The session restriction changes the records with the instruction fixed. Each comparison uses the answers that were actually generated. These are additional policies with a shared set of grades.

| Dataset and change | Base /80 | Alternative /80 | Layer 30 /80 | Fixes / losses | Better choice when grades differ | Same policy under majority |
|---|---:|---:|---:|---:|---:|---:|
| LoCoMo, use only one session | 37 | 22 | 36 | 2 / 3 | 16/19 | 41 vs 40 |
| LongMemEval, use only one session | 36 | 33 | 37 | 4 / 3 | 9/13 | 37 vs 38 |
| LoCoMo, apply instead of recall | 35 | 37 | 38 | 3 / 0 | 4/4 | 38 vs 36 |
| LongMemEval, apply instead of recall | 37 | 43 | 37 | 2 / 2 | 3/12 | 37 vs 37 |

On LongMemEval the probe selected apply 33 times, fixing just two of nine available misses and losing two of the three answers for which recall alone succeeded. Despite strong AUC on each instruction, its advantage for apply was higher in only 2/27 comparisons of a question favoring apply against one favoring recall. Under majority the analogous fraction was 1/16. The simple entropy policy reached 42/80 and fixed apply reached 43/80. LoCoMo had only four informative questions, and the apparent gain rests on three repairs. A method that always chose all sessions would have picked correctly on 17/19 LoCoMo restriction disagreements.

**Exact accounting.** For a pair of predicted probabilities write m for their mean and d for the second minus the first. Define M,D analogously for binary outcomes. The mean Brier loss across the two answers is exactly

    (m − M)² + (d − D)² / 4.

Only the second term tests the forecast of the change. Giving both predictions their own mean would set d to zero. The gain over that control is (2dD − d²)/4. When both grades coincide, choosing an arm is immaterial and a nonzero d adds error. When the grades differ, the sign of d determines the choice except at a tie. Magnitude still matters for calibration. This identity follows by expanding two squares. It is an evaluation tool.

| Layer 30 gain vs confidence | Total | Question mean | Difference | Difference vs setting d = 0 |
|---|---:|---:|---:|---:|
| LoCoMo restriction | .07188 | .06148 | .01040 | .01995 |
| LongMemEval restriction | .12518 | .12400 | .00118 | −.00326 |
| LoCoMo instruction | .07333 | .07329 | .00004 | −.00076 |
| LongMemEval instruction | .07252 | .07392 | −.00140 | −.00515 |

The difference term for LoCoMo restriction beat zero [ .009, .030 ] and replicated in sign under majority [ .018, .035 ]. The instruction difference did not. This is a counterexample to treating all interventions as equally hard to predict. It also means a useful change forecast can still lose to a strong fixed choice. All quantities here were derived after viewing these natural policy scores. The next dataset tests the pattern prospectively.

## 21. What can a residual edit actually control in dialogue?

Use [all 160 question pairs](divergence_scores.json) from section 18. The two archived answers were identical for 19 LoCoMo and five LongMemEval questions. This leaves 61 and 75 pairs with a token at which the continuations diverge. Reconstruct each answer from the stripped generated text, append its recorded stop token, and force only its common prefix. Ten of 136 forks involve stopping. Use each member as both donor and recipient. The unedited Transformers top token matched the corresponding observed vLLM continuation on 120/122 and 139/150 directions. All 13 mismatches remain in the comparison.

A matched swap takes the donor state from the same conversation, with the other instruction. An empty edit takes the instruction difference for that very question and common prefix with **all records removed**, and adds it to the original full-context residual. Equalizing its norm with the true in-context difference tests amplitude. Rotating the unscaled empty edit tests generic disruption. All edits act on the last position before divergence. The original conversation stays available to the subsequent layers.

| Direction count favoring the donor token over the recipient | Matched | Empty | Empty at matched norm | Rotated | Matched minus scaled |
|---|---:|---:|---:|---:|---:|
| LoCoMo, layer 24, 122 | 79 | 41 | 54 | 24 | +20.5 pp |
| LongMemEval, layer 24, 150 | 82 | 51 | 58 | 29 | +16.0 pp |
| LoCoMo, layer 36, 122 | 115 | 40 | 49 | 8 | **+54.1 pp** |
| LongMemEval, layer 36, 150 | 127 | 51 | 55 | 21 | **+48.0 pp** |

The primary layer-36 LoCoMo difference had a source interval of +41.7 to +65.9 points across nine conversations. Each question contributes both directions together. LongMemEval has one source group. The mean cosine between instruction differences with and without records decreased with depth, from .538 to .368 on LoCoMo and .577 to .377 on LongMemEval. These results reject the strong explanation in which a single portable change of instruction fully accounts for the response at this site. Removal also changes position and length. A matched swap carries all donor information at that position and is a positive control for answer influence.

**The generated prefix matters for interpreting the control.** When the first token differed, the empty edit and its rotation favored the other token on 4 versus 6 of 28 directions on LoCoMo and 13 versus 12 of 56 on LongMemEval. The complementary later-token subsets gave 36 versus 2 of 94 and 38 versus 9 of 94. The prefix itself can contain memory information. A common continuation may also constrain formatting. Which token differs first is an observed property of a pair of answers, so these slices do not isolate the causal effect of a prefix.

**What about correct answers?** At layer 36 the unrestricted top token was the other continuation on 115/122 and 125/150 directions for the matched swap. Scaled empty edits reached 44/122 and 47/150. Only four and twelve questions had different primary grades. Within those, the matched swap followed the better donor on 4/4 and 9/12 directions and the worse donor on 4/4 and 10/12. Majority verdicts gave 6/6 and 8/10 in each direction. Restricting post hoc to pairs where both recorded tokens replayed correctly left 4 and 9 primary grade disagreements. In this subset transfer was symmetric at 4/4 and 8/9 each way.

This is direct evidence of a controllable choice of continuation. The paired information available to the experimenter does not tell a running model which continuation deserves credit. The fork may involve punctuation, style or stopping. We did not roll out edited sequences or score them as new answers. The evidence does not attribute specific natural errors to forgotten facts, incorrect composition or decoding alone.

## 22. What survived on different conversations?

[External test and forecasts](external_scores.json) · [Registered criteria](MECHANISM.md) · [Commands and data attribution](NEXT.md)

The original LoCoMo and LongMemEval material had already informed the design. To test a specific prediction on other sources, freeze the procedures at af8a825, then select eight histories of the [BEAM 100K split](https://huggingface.co/datasets/Mohammadta/BEAM/tree/3205395e897e7318c7b094ef4e6047b9b82dbb03) with 20 questions apiece. One history matched previously accessed data and was excluded. The selected histories had eight distinct seed IDs, zero full-session or exchange matches with the prior normalized corpus and no shared question text. No new individual text, answer or grade was inspected before selection. This is evidence of separation under the implemented checks. Shared generation templates, broader historical exposure and model pretraining remain possible. BEAM uses constructed conversations.

Use the same ten matched turns and their associated reply pairs for both policies. No task name or event inventory is supplied. The frozen pre-answer probes use only the same 80 chronological labels as before. Independent grading uses the previously fixed criterion prompt. Each response needs full credit on **every** rubric item to count as correct. Mean credit gives each question equal weight. This differs from both the binary reference grader and the official BEAM task-specific scoring.

| Policy | Strict /160 | Failures | Complete pairs vs recall | Fixes / losses | Mean credit | Strict under majority /160 | Majority failures |
|---|---:|---:|---:|---:|---:|---:|---:|
| Recall | 40 | 1 | 159 | 0 / 0 | .323 | 39 | 4 |
| Apply | 44 | 4 | 156 | 11 / 6 | .384 | 45 | 5 |
| Wording rule | 39 | 3 | 157 | 2 / 2 | .331 | 39 | 7 |
| Confidence | 41 | 3 | 157 | 6 / 4 | .329 | 41 | 6 |
| Geometry | 43 | 4 | 156 | 10 / 6 | .368 | 44 | 5 |
| Layer 30 without records | 42 | 4 | 156 | 7 / 4 | .374 | 43 | 4 |
| Layer 30 | 43 | 3 | 157 | 8 / 4 | .365 | 43 | 6 |

All 160 recall generations and 159/160 application generations stopped successfully. One application response failed repetition detection. The 420 criteria produced 785 distinct grading requests across the valid answers. Three first verdicts were invalid. In three shuffled passes, 11/2,355 individual grades were invalid, 62 requests had conflicting valid grades, and seven lacked two identical valid votes. Failures count zero. Paired changes exclude missing pairs, so their net can differ from the difference in full-denominator counts.

**No qualified winner.** Apply versus recall gave a complete-pair strict difference of +3.21 points [−1.28, 7.79]. Under majority the change was +10/−4 over 152 pairs. Mean credit rose 6.97 points [3.26, 10.65] on complete first-pass pairs. On the 17 valid strict disagreements, the layer-30 rule chose correctly 10 times. Always applying chose correctly 11 times. Against application the probe made two repairs and three regressions on 156 pairs, and one repair and three losses on 154 majority pairs. Insufficient valid pairs and only eight histories preclude a deployment recommendation. See the [full leaderboard](LEADERBOARD.md) for controls. The fixed order of histories gives the following strict counts, with failures included.

| History | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Recall /20 | 4 | 7 | 6 | 5 | 6 | 6 | 6 | 0 |
| Apply /20 | 7 | 5 | 6 | 5 | 5 | 7 | 7 | 2 |
| Layer 30 /20 | 6 | 4 | 7 | 5 | 6 | 7 | 7 | 1 |

### A stricter falsification of the predictive claim

Layer-30 AUC fell to .596 for recall and .584 for application. Confidence gave .543 and .631. Entropy reached .651 on application. The expected ranking advantage on **both** instructions failed. Brier improved over confidence on recall by .0351 [−.0008, .0666] and on application by .0364 [.0063, .0587]. The probe with records did slightly worse than the one without them on recall, .2260 versus .2215. Neither instruction gave a clear source interval favoring the use of records in the forecast.

The narrower prediction at 119b993 held. The gain over confidence was .03577 [.00477, .05887] overall, comprising .03516 in the mean term and .00061 [−.00417, .00493] in the difference term. The latter also failed to improve over simply setting d = 0, with a gain of −.00199 [−.00631, .00129]. Majority gave the same pattern. Yet interpreting that shared term as successful question ranking would be wrong.

An [additional audit](calibration_audit.json) separates the average rate from differences among questions. In the notation of section 20, the average squared shared error is the squared mean of (m−M) plus its variance. The first term measures a global offset. The second describes the remaining variation in errors after subtracting that offset. Positive values below favor layer 30 over calibrated top probability. These are differences in loss on observed outcomes, with no refitting.

| Test on recall and application | Overall Brier gain | Global offset | Variation among questions | Difference between instructions |
|---|---:|---:|---:|---:|
| LoCoMo | .07333 | .01911 | .05418 | .00004 |
| LongMemEval | .07252 | .00117 | .07274 | −.00140 |
| BEAM | .03577 | .04635 | **−.01119** | .00061 |
| BEAM, only 156 valid pairs | .03608 | .04552 | **−.01070** | .00126 |
| BEAM, majority | .03277 | .04635 | **−.01482** | .00124 |

The training rate was .550. The new strict success rate was .2625. Confidence averaged .525, layer 30 averaged .412 and geometry averaged .832. The lower mean prediction alone accounts for more than the entire apparent Brier advantage on BEAM. Even the benefit for variation among questions did not survive the change of source, presentation length and grading rule. Those three changes happened together. The test cannot establish which caused the reversal. The true test rate is available only for this audit. We never used it to recalibrate a prediction.

## 23. Does direct supervision of the change solve the problem?

[Fit receipts and paired results](contrast_heads.json) · [Training code](../../spark_e4b/contrast_head.py)

This retrospective test was specified at 68e27e2 **after** seeing the BEAM results. Train a ridge head to predict D from the residual difference between application and recall, using the two states just before any output is visible. Fit an intercept at the training mean, normalize centered examples, use unit ridge and clip to [−1, 1]. Choose application only for a positive effect. A pointwise comparator uses the same labels to learn the individual outcomes. Two controls instead predict D using the mean residual and the change without records. A constant using the training effect always chooses application on these splits. The generative weights remain frozen.

| Train → evaluate | Changed training grades | Constant | Pointwise | Difference | Fixes / losses vs constant | Majority difference |
|---|---:|---:|---:|---:|---:|---:|
| LongMemEval → LoCoMo | 12/80 | 37/80 | 37/80 | 36/80 | 0 / 1 | 36/80 |
| LoCoMo → LongMemEval | 4/80 | 43/80 | 39/80 | 40/80 | 2 / 5 | 39/80 |
| Both → BEAM | 16/160 | 44/160 | 41/160 | 42/160 | 1 / 3 | 42/160 |

The BEAM comparison against the constant used 156 complete primary pairs. The difference policy had four failed items, six under majority. Its squared prediction error on D was .1453 versus .1125 for the constant. On LoCoMo and LongMemEval the corresponding comparisons were .0677 versus .0519 and .1558 versus .1469. The blank control tied the difference head on the two original benchmarks. The head failed to beat the stronger fixed instruction on any primary transfer. Only 16 of 160 training questions distinguish the two actions. The result rejects this small-data recipe. It gives little information about substantially larger or differently supervised training sets.

## Campaign decision

**Keep the original reader and the benchmark-specific explicit memories.** A wider linked timeline for LoCoMo and the perspective filter for LongMemEval remain the best supported all-Gemma choices within the original matched panel. The new instruction deserves further scrutiny on natural use requests because it can change what is answered. The original preference-following explanation failed. The BEAM comparison failed its completeness criterion. No method from the hidden-state study clears the deployment rule.

The strongest controlled result is the coexistence of readable inputs and a context-dependent effect of changing them. The closest real-data result is the distinction between controlling a continuation and knowing whether it will earn credit. A synthetic experiment usually fixes the event, its state space, the valid operation and a decisive scoring rule. In conversation each is uncertain. A better final operation can have little effect if the relevant events were missing or if every proposal makes the same semantic mistake. A good predictor can likewise get the common part of two outcomes right while missing the small difference that matters for selection.

The experiments support this **diagnostic distinction**. They do not show that one neural mechanism explains the failures across tasks or models. Probe success, context-dependent steering, entity tracking and the gap between pooled and within-question discrimination have close precedents in [related work](RELATED_WORK.md). The controlled sign reversal follows from the truth table for a pure output code. The squared-error decomposition is an identity. Neither warrants a standalone novelty claim.

A decisive further test would change a single event in an otherwise identical conversational history, retaining naturally phrased questions. Cross events that should change the answer with plausible but irrelevant changes, vary whether the referent is explicit, and have independent humans verify both worlds and acceptable answers. Predict the signed effect of the edit before generation with the question, answer format and scoring rule fixed. Check a second model family with accessible activations. A theory would need to predict the failures and repairs for unseen authors better than an output-only control. That evidence is still missing.
