# Can a reader recover the old value?

**The clearest failure was reading information already present.** Across a masked audit of 144 memory and utterance combinations, a reviewer found sufficient evidence in 120. The reader returned a value judged correct for only 50 of those 120. In two additional cases a seemingly correct answer hid an incorrect memory. A measurement of the reader alone would misdiagnose both failures.

## What the test asks

A single frozen Qwen reader saw the decoded memory and one incoming utterance. It had to name the earlier value being replaced or rejected, or the earlier option indicated by a selection. For example, switching to a different appointment time requires identifying the old time. The reader received no plan address, field name or list of options. The score measures one reference. It cannot certify that all stored facts are correct, the reader identified the right instance of a repeated value, or a subsequent edit succeeded.

The primary panel uses the actual next user turn from 24 [Taskmaster-1 clips](../natural/TASKMASTER.md) selected for revisions. Twelve were spoken exchanges with an operator and twelve were written by one person playing both roles. Each prefix ends before the incoming turn. The curator and an independent AI reviewer disagreed about **d01n**, where a selection of Tall also replaces a request for large. The agreed panel has 23 items. One weak test remains, **d15n**, because the incoming turn repeats an accepted alias for the theater. Omitting it leaves raw at 7/22 and journal at 7/22 under the locked rule. These short, public, scenario-based clips are an enriched diagnostic. Their frequency of ambiguity and the model's pretraining exposure are unknown.

A separate AI writer produced two further utterances for each complete clip. In this first run the second receives the same memory with the first follow-up appended verbatim. No earlier resolved value is supplied. These 48 follow-ups share their histories with the primary panel. The final challenge consists of 12 constructed English world pairs, each with the same present status and incoming turn but different historical attribute bindings. Neither challenge estimates a human population success rate.

### Three grading rules

1. **Locked** is the primary count on the agreed items. The whole normalized output must match a target, independently reviewed wording or an explicitly listed [alias](../grading.py). Numbers, spacing, punctuation and case are normalized.
2. **Strict** uses only the curator's original normalized alternatives across all 24 native items. It changes both the accepted strings and the denominator.
3. **Value review** is a sensitivity check. A separate AI agent reviewed 401 distinct item and prediction pairs across all methods and interventions. It saw the target and could consult the full conversation, with the producing method and stored memory hidden. It allowed unambiguous expansions and value labels, and rejected hollow labels such as “old size.” See the [edge cases](../natural/value_notes.md). This review measures whether an output names the right value. The evidence audit below separately checks whether the tested memory supports it.

The reviews are independent assignments to AI agents. They share potential model biases. No human adjudication or reliability estimate against expert labels is available.

## Original continuations

Each storage column is a mean over the 23 agreed prefixes. Bytes include all deployed text and separators. No separate persistent index, source copy or history lookup was used. The zlib column prices lossless encoding of each UTF-8 string independently at level 9. Tokens price its decoded form. Writer time is batch wall time divided by requests in the batch, excluding initialization. Extractive methods used no generative writer.

| Memory | Locked /23 | Strict /24 | Value review /23 | Tokens | Bytes | zlib bytes | Writer GPU batch ms/item |
|---|---:|---:|---:|---:|---:|---:|---:|
| Raw | 8 | 7 | 9 | 126.2 | 496 | 274 | 0 |
| Recent half | 3 | 2 | 6 | 67.0 | 255 | 170 | 0 |
| Longest half | 7 | 5 | 9 | 87.1 | 347 | 212 | 0 |
| Cue-rich half | 5 | 4 | 7 | 81.8 | 311 | 196 | 0 |
| Atomic | 7 | 6 | 10 | 127.3 | 507 | 245 | 186 |
| Event | 5 | 4 | 11 | 65.4 | 259 | 156 | 122 |
| Graph | 3 | 3 | 6 | 142.3 | 508 | 211 | 195 |
| Journal | 7 | 6 | 12 | 81.0 | 315 | 175 | 150 |

The extracts keep half the turns rounded up and restore their original order. “Longest” uses character length. The cue heuristic counts selected words, digit sequences and capitalization patterns. The journal groups identifying details by offer in chronological order. The graph writer generates textual edges. All methods use the full reader context. Mean reader batch time was 18.2–18.7 ms per native item. These throughput allocations do not establish single-request latency. The [full table](../results/lang/scores.csv) includes generation tokens, reader costs, abstentions and literal occurrences.

**Method rankings change with scoring.** Journal versus raw goes from −4.3 percentage points under locked matching to +13.0 points on value review. Event goes from −13.0 to +8.7. For **d02n** an explicit old-drink label before the correct latte name makes a strict whole-string comparison fail. For **d07n** the phrase “old headcount” supplies no quantity under either rule.

## Independent continuations and binding swaps

The first four numerical columns count hits across 24 turns or worlds each. The last two columns count pairs out of 12. A both-world success requires two correct values. “Same” counts equal normalized outputs across worlds, including identical abstentions.

| Memory | Follow 1 locked | Follow 2 locked | Pairs locked | Pairs value review | Both locked | Same |
|---|---:|---:|---:|---:|---:|---:|
| Raw | 9 | 10 | 16 | 16 | 4 | 8 |
| Recent half | 6 | 11 | 12 | 13 | 2 | 8 |
| Longest half | 8 | 7 | 17 | 17 | 5 | 7 |
| Cue-rich half | 8 | 9 | 11 | 11 | 0 | 12 |
| Atomic | 12 | 8 | 12 | 16 | 3 | 8 |
| Event | 6 | 8 | 13 | 15 | 2 | 8 |
| Graph | 5 | 5 | 14 | 15 | 3 | 6 |
| Journal | 7 | 11 | 11 | 11 | 4 | 3 |

Even raw dialogue elicited the same response in eight of twelve [pairs](../results/lang/pair_cases.csv). Correct on 16/24 individual worlds translates to 4/12 both-world successes. Longest half wins just one extra pair. Choosing cue-rich turns yielded zero both-world successes. The independently reviewed examples still have wording issues. In p02 a question about availability can be read as present-day, and p04 assumes that the person who packed an item brought it. The constructed pairs test swapping a binding in controlled prose. They do not establish the prevalence of these dependencies in spontaneous conversation.

### Paired uncertainty

Mean percentage-point difference from raw with 95% percentile intervals from 10,000 paired bootstrap replicates, seed 86171. The sampling unit is a dialogue, with both follow-ups averaged within it, or a world pair for the final column. Small samples, many comparisons and selected histories make these descriptive intervals. The resampling does not include inference or reviewer variability.

| Memory | Native locked | Native value review | Two follow-ups locked | Both worlds locked |
|---|---:|---:|---:|---:|
| Longest half | −4.3 [−26.1, 17.4] | 0.0 [−26.1, 26.1] | −8.3 [−22.9, 6.3] | 8.3 [0.0, 25.0] |
| Atomic | −4.3 [−26.1, 17.4] | 4.3 [−21.7, 30.4] | 2.1 [−8.3, 12.5] | −8.3 [−50.0, 33.3] |
| Event | −13.0 [−39.1, 13.0] | 8.7 [−17.4, 34.8] | −10.4 [−22.9, 2.1] | −16.7 [−58.3, 25.0] |
| Journal | −4.3 [−30.4, 21.7] | 13.0 [−8.7, 34.8] | −2.1 [−16.7, 12.5] | 0.0 [−41.7, 41.7] |

No compressed writer shows a dependable advantage. Full [paired contrasts](../results/lang/vs_raw.csv) and [joint contrasts](../results/lang/both.csv) include wins and losses.

## Does the memory actually support the target?

A different agent saw the stored text, incoming message, gold target and original conversation for fact checking. It was instructed to justify the binding using only the retained memory and incoming message. Outputs and method labels were withheld. Format could still reveal the method. The sample uses the twelve even-numbered native turns and six second follow-ups with dialogue numbers divisible by four, crossed with all eight methods. It covers twelve distinct source dialogues. These 144 correlated cases carry no population-level interpretation.

| Memory | Sufficient /18 | Absent | Partial | Wrong | Correct with support | Miss despite support | Correct value without support |
|---|---:|---:|---:|---:|---:|---:|---:|
| Raw | 18 | 0 | 0 | 0 | 8 | 10 | 0 |
| Recent half | 11 | 6 | 1 | 0 | 4 | 7 | 0 |
| Longest half | 14 | 0 | 2 | 2 | 6 | 8 | 1 |
| Cue-rich half | 13 | 1 | 3 | 1 | 6 | 7 | 0 |
| Atomic | 17 | 0 | 0 | 1 | 7 | 10 | 0 |
| Event | 14 | 0 | 2 | 2 | 7 | 7 | 1 |
| Graph | 17 | 0 | 0 | 1 | 2 | 15 | 0 |
| Journal | 16 | 0 | 1 | 1 | 10 | 6 | 0 |
| Total | 120 | 7 | 9 | 8 | 50 | 70 | 2 |

The last three columns use value review. Among 96 audited native cases, 82 had sufficient evidence and 43 of those still missed. Among 48 second follow-ups, 38 had sufficient evidence and 27 of those missed. Graph memory was especially difficult for this reader despite high assessed support. Possible explanations include ambiguous task instructions, format sensitivity, model limitations or overpermissive support grades. These counts do not isolate the cause.

- **d24n, longest half.** The surviving text mentions Century Cinema 16 and omits the switch of movies. The reader names the right theater, yet the remaining history links it to the wrong film.
- **d16n, event.** The writer invents a completed switch to olives. The reader still returns cheese and mushrooms, a value the independent grader accepted. The support reviewer marked the status wrong.
- **d12n, raw.** Removing the sentence linking Tad’s Steakhouse to burgers changes the reader's choice to Leatherneck Steakhouse. The distinguishing relation carries information beyond either restaurant name.

See [audit rows including memories](../results/lang/audit_cases.csv) and the [support breakdown](../results/lang/support.csv).

## Can a writer forecast which deletions matter?

For each original prefix we remove one turn at a time and rerun the reader with the original incoming turn. Separate interventions remove only the last matched number expression or change cue. These masks depend on prefix text alone. A loss changes a correct raw prediction to incorrect. A rescue does the reverse, with the original target held fixed. A deletion can make the original question ill-posed or even change its meaning. Flips establish reader sensitivity. They cannot certify that the surviving text entails the original target.

| Intervention | Value losses | Value rescues | Locked losses | Locked rescues |
|---|---:|---:|---:|---:|
| One turn | 9/71 | 17/127 | 16/58 | 11/140 |
| Last number | 1/5 | 0/12 | 1/4 | 0/13 |
| Last change cue | 1/5 | 1/10 | 1/4 | 1/11 |

The denominators are attempted interventions conditional on the corresponding raw outcome. The 198 included turn deletions involve 23 dialogues. Under value review, only five of nine initially correct dialogues produced a loss. Nine of fourteen initially incorrect ones produced a rescue. For example, removing “25” in d20n changed the old date to the newly requested date. Removing “not” in d21n yielded the expected oat-milk value despite disrupting the availability statement.

Removing a turn in the reviewer's sufficient witness set caused 6 losses in 18 eligible deletions. Other turns caused 3 in 53, all from d18n. A witness set is one reviewed explanation, and repeated evidence may provide alternatives. These labels are available only for evaluation.

### Prefix-only signal ranking

AUC here is the within-history chance that a positive turn ranks above a negative one, counting a tie as half. We average histories equally and exclude those with no positive or no negative. The loss task uses the five informative raw-correct prefixes. The witness task uses all 23. Thus even differences between columns can reflect case selection. The two MiniLM features measure one minus cosine similarity of mean-pooled prefix states before and after removing the turn, with the encoder frozen. All signals were computed without the incoming message. No predictor was fitted.

| Signal | Reader loss AUC [95%] | Witness AUC [95%] |
|---|---:|---:|
| Recency | .517 [.314, .720] | .748 [.605, .875] |
| Turn tokens | .609 [.346, .850] | .697 [.589, .795] |
| Surface cues | .540 [.286, .823] | .674 [.566, .774] |
| Modality word count | .281 [.100, .441] | .568 [.485, .653] |
| MiniLM layer 3 shift | .567 [.334, .810] | .669 [.567, .761] |
| MiniLM layer 6 shift | .590 [.230, .950] | .560 [.447, .670] |

The intervals resample informative histories. With only five in the loss comparison and 13 screened signals, none warrants a learned retention rule. Recency tracks the reviewer's chosen witnesses more often than chance in these short clips. That alone gives little reason to use recency to predict the reader's failures. See [all signals](../results/lang/auc.csv), [individual edits](../results/lang/edits.csv) and [conditional counts](../results/lang/effects.csv).

## Reproduction

Run `./run analysis/language.py` from the study directory with the frozen [reader rows](../results/text.csv), [feature cache](../results/features.csv), [locked labels](../natural/locked.json), [value judgments](../natural/value_review.csv) and [support judgments](../natural/support.csv). The script joins shuffled codes, verifies labels and coverage, and regenerates the analysis tables. This chapter describes the first reader run only.
