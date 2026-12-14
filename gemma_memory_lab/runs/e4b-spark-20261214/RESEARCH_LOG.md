# DGX Spark research log

## 2026-12-14 · Development study 1

Rebuilt a prior private question panel by hashed IDs, with six questions from each of five LoCoMo conversations and 30 LongMemEval-S questions. Its sampling history is uncertain. All development observations are retrospective. All answers and grades were generated afresh. The question-date cutoff was applied before memory construction. Derived values, gold, category, witness flags and evaluator outcomes were excluded from the source writer and benchmark inference. Linked memories add occurrences within one conversation, retaining the original speakers, captions and dates without synthesizing profile updates.

We expected adjacent replies to recover event identity and missing members. Compare raw BM25 top ten, expanded replies grouped by session, and straight relevance order at matched cardinality. Reader, question order, seed and independent grading were identical. [Results](RESULTS.md) and [commands](NEXT.md).

On LoCoMo, all marked turns became available for eight additional questions. Six became correct. On the 14 questions whose marks were already present the model improved twice and regressed once. On LongMemEval, neither of two newly covered questions became correct. Of 21 already covered, two regressed. One answer replaced an explicit preference with a restatement of the question. Another omitted a calculable fare difference. The one improvement involved abstention. One source gap and three cases without marked witnesses remain in the denominator.

Marked evidence does not guarantee semantic sufficiency. One anonymized reference requires a name absent from the marked turn. A model can also fail with adequate evidence. Two reported values for the same mortgage were available in both prompts, but Gemma returned the earlier one. Elsewhere a relative date was anchored on the report day, and a supported pair of visits was named without giving the requested count. A terse abstention was accepted for some items and rejected for another. Reference-based grading is a measurement with possible errors.

## Follow-up design

Separate the reader instruction, date rendering and order effects. Test a perspective filter and retrieval over attributed statements, and compare a Gemma brief with direct reading. The first order-only process was interrupted after a batch of 32 with no completed output artifact. Its full 60 examples were requeued with a decoder guard that fails repeated patterns. Repeat the raw and linked conditions under the guard. Do not use any partial batch as a score.

Before those results, freeze [120 additional question hashes](../../spark_e4b/reserved_ids.json). The five remaining LoCoMo histories and a 60-question LongMemEval panel were selected without using scores. Exclude all direct normalized full-session duplicates across development and reserve. This left 1,498 distinct session texts in development and 2,542 in reserve, with 155 prospective questions rejected. Earlier source audits and the connected LongMemEval corpus preclude a blanket claim of unseen natural data. Use independently generated counterfactuals as a distinct check.

## Repeat and training decision

Under the decoder guard, seed 18 raw and linked were again complete, yielding 7/30 vs 13/30 on LoCoMo (+7, −1) and 16/30 vs 15/30 on LongMemEval (+1, −2). The only flipped grade between repeats was a linked LoCoMo response about the month of an event. Repeats measure execution sensitivity on the same questions. The new [paired aggregates](repeated.json) use one repeat per comparison.

Gemma frequently produced different answers under the two source presentations, including giving an unsupported abstention despite the personal fact being present. We tested whether learning to choose between freely generated answers would improve verification of updates and uncertainty. Freeze the two answers, use perspective-filtered reports, compare both option orders and select by their antisymmetric A/B logit margin. Test the base model and a supervised rank-one correction to two output rows. The training set contains 192 generated scenes, each represented in both choice orders, seed 41079. No benchmark item or grade teaches the adapter. Natural comparisons use the actual predictions from the seed 18 repeat. Reuse each selected answer's own independent grade. The separate labelled two-choice diagnostic is not a free-generation benchmark.

## Prospective mechanism test

The pair chooser has a hard bound on these development predictions. Even an oracle choosing correctly whenever either seed 18 answer is correct could reach only 14/30 and 17/30. To address joint failures, test a new source-derived calendar representation that resolves unambiguous relative dates per utterance and lists distances between candidate event dates. The model must identify the relevant pair. Compare on development against the same perspective-filtered reader, and on synthetic tasks against direct generation. Never pass a latent duration or a marked evidence selector to this calculation.

Freeze two free-response representations, plain and calendar, on an additional test of 128 new narratives in 64 pairs. Use seed 568832, different wording, owners, inventory, quantities and years. No question or result has been drawn for these stories yet. Use strict normalized full-string equality. The four families are elapsed time, inventory after gifts, corrections scoped to one attribute and insufficient evidence. Treat the paired design and repeated templates as limitations. No result changes either method on this set.

## Supervised model experiment and brief audit

Transformers 5.15.0 on the Spark loaded the pinned BF16 checkpoint without missing or unexpected tensors. Freeze E4B hidden states h. For A and B only, use output rows wA + d and wB − d. Apply the native 30 tanh(logit/30) cap. Optimize binary next-token cross-entropy plus 0.1 times squared norm of d using 32 full-batch AdamW steps at 0.001, with 0.01 weight decay. The rank-one update can change a relative preference without modifying input embeddings or any other output row. Subtract the reversed-order margin from the forward margin to cancel additive position bias. [Results](RESULTS.md) show a large gain under matched templates. The unlabelled benchmark selector is a separate test.

A [citation audit](brief_audit.json) checked simple bracketed integer references. Among 520 distinct item/citation pairs, 519 referred to available records. However, one brief omitted the later amount despite the correct update being retrieved. A second dropped a denominator, then asserted it was absent. Another correctly converted a relative date missed by the direct reader. This motivates a statement register that preserves each speaker's declarative asides alongside their report date. Also test moving the current question outside a delimited archive to avoid confusing the query with a quoted report.

## Natural chooser and counterfactual error localization

Three choices changed with no grade changes. Both selectors scored 13/30 and 14/30, so keep the original model. A complete choice oracle has little room to help here. The order-only reattempt produced a real repeated sequence. Its failure counts against the operational denominator and disqualifies it as a winner.

Of 32 raw possession questions, 31 answers undercounted by one. The confounder was another speaker disposing of an item with a shared description. On completed-activity questions the reader usually repeated the initial count even after the planned event was explicitly completed. On elapsed time, adding resolved dates moved from 3/32 to 28/32. Test speaker isolation, expand coordinated items with cautious within-speaker references, then add local status and date hints. Test the last construction on real dialogue too, retaining other speakers as secondary evidence. The generic derived profile card is a stress condition. It improved six net answers overall while causing 15 regressions. That does not establish the safety of a global update operation.

## Predeclared natural selection and confirmation

After inspecting some development outputs and the initial grades, but before opening any additional natural panel, lock the decision rule in select_method.py. Require 60/60 valid answers and grades across both benchmarks to nominate an arm. Nominate one per suite by independently judged correct count, ties in the declared arm order. Repeat the union of nominees and the raw and linked controls. Select per suite by summed correct over the two runs, then by the lower of the two scores, then declared order. Freeze the selected names and aggregate hashes before generating reserve inputs. Compare against raw on the frozen reserve, reporting linked as a secondary control. In the fixed-reader study, keep the Qwen reader unchanged while comparing raw, linked, Gemma brief alone, and sources plus the same Gemma brief. The benchmark tracks are separate.

A development annotation caveat emerged on review. A later self-report estimated a value as close to a round number, whereas an earlier report gave an exact number. The reference expects the rounded value. A correctness-oriented method should preserve the uncertainty. No special handling or edits to gold or verdicts are made.

## Frozen calendar transfer

Commit 4e1f318 fixed the challenge before drawing sources. Each passage includes a report by an unrelated person. The calendar enumerates all pairwise candidate date distances without seeing the current question or reference. The language model still has to bind events to their owners. If r is the report day and a the signed displacement from the report, the interval is (r₂ − r₁) + (a₂ − a₁). Subtracting report days alone is exact only when the displacements cancel. On 16 fresh interval pairs the plain reader had zero correct answers, and the calendar reader got both variants right in all 16. Three other template families stayed at ceiling. This is a bounded test of event arithmetic and selection, with an answer space constrained by derived values. It does not show that arbitrary temporal phrases or natural event identity have been solved.

## Scoped update hypothesis

On the development interventions, person filtering alone fixed all 31 possession errors. It did not fix the cancellation/completion distinction. Splitting a conjunction and adding a possible reference left only 16/32 correct on completed events. For a further synthetic diagnostic, extract a separate set of completed events by actor and object. Resolve a demonstrative only to the unique matching plan from the same actor's preceding report. Keep plans and cancellations out of the completed set. Join this with speaker isolation and event arithmetic. Freeze before reading the new results. This narrow language recognizer is exposed to the development templates. It cannot be nominated in the natural benchmark screen. The alternate-vocabulary transfer shares structure with development and prior choice diagnostics.

## Development screen and judge instability

The [leaderboard](LEADERBOARD.md) records 960 planned answers across 16 arms. Of these, 959 finished and were judged. One order-only generation repeated and was excluded from valid pairs. The leading LoCoMo arm was the wider dialogue timeline (21/30). The leading LongMemEval arm was the perspective filter (23/30). [Contrasts](contrasts.json) include the controls and failure-aware paired changes. Widening from the timeline fixed six and lost one on LoCoMo, but fixed and lost two apiece on LongMemEval. Moving from the unfiltered timeline to the perspective filter changed four LongMemEval errors to successes and lost one. No removal of other speakers occurs on LoCoMo. Its 30 rendered prompts match, so any LoCoMo difference there is noise.

The new day-intervention prompts affected five LongMemEval questions. Both methods answered all five correctly. All three losses elsewhere were flips in the judge's verdict on identical candidate strings with identical judge token IDs. Across the screen, seven of 539 distinct grading inputs had inconsistent verdicts. Greedy decoding was measurably unstable under different batches. Preserve every original grade and the locked nomination rule. Add a separate sensitivity analysis on each panel and role. Deduplicate identical judge inputs by digest, regrade in three independent deterministic hash orders with the unchanged prompt, and use the majority for every identical answer. Do not select on this audit. Repetition of the same model cannot correct systematic grading bias.

## Controlled free response

See [development](probes_full.json) and [changed vocabulary](transfer.json). The explicit completed-event set plus person filtering and date arithmetic reached 192/192 in the narrow development grammar. Under a vocabulary and entity change, it scored 173/192 against 109/192 for plain records (+66, −2). Possession fell to 18/32, and unconfirmed purchase became another source of error. This is template-sensitive performance. The event identity rule is a research hypothesis for broader language. It did not enter the natural leaderboard.

## Replication and lock

The wider timeline remained ahead on LoCoMo, scoring 20/30 in the repeat versus 7/30 raw (+14, −1). Across five conversations the repeat difference was +43.3 points, with a descriptive 95% cluster bootstrap interval from +20 to +60 points. On LongMemEval the perspective filter scored 22/30 against 16/30 (+6, −0). Its single connected group prevents an independent cluster interval. Commit 7af47e4 froze the selected methods, screen and repeat aggregate hashes before generating any reserved inputs. The fixed-reader comparison includes all four planned conditions on the same questions without tuning on the reserved answers.

The [source-stage audit](trace_dev.json) joins reference marks only after generation. On LoCoMo, all marked turns reached the wider reader on 24/30 questions. It answered 20 of those correctly, including nine of ten newly covered items. On LongMemEval, the linked reader and the perspective filter both saw all marked turns on 23/30. The linked reader answered 12 of those correctly and the filtered timeline answered 19. A raw-to-filtered gain includes both the transformed presentation and the change in which turns are visible. In the audit file, the comparison is against raw for direct arms and against linked for briefs. Brief coverage counts valid numeric citations, not a proof that the brief expressed each fact.

## Shared-verdict audit on development

Among 1,199 judged answers spanning screening and repeats, 543 unique inputs went to the grader. Of 249 inputs seen more than once, nine had inconsistent original verdicts. Three new shuffled passes produced 20 split votes, with all 1,629 verdicts valid. The [shared majority audit](shared_dev.json) preserved the development gains. The wider reader scored 21/30 versus 8/30 in both runs. The perspective-filtered reader scored 23/30 and 22/30 versus 16/30. The five day questions stayed correct in both conditions and the calendar arm tied the filter after enforcing identical verdicts on identical inputs. The same model's vote does not resolve reference errors or systematic judge bias.

## Frozen natural transfer

The [primary confirmation](confirmation.json) completed all 480 planned reader outputs and grades across four arms. No panel or method was changed after the freeze. On LoCoMo the wide timeline scored 30/60, raw 20/60 and plain links 28/60. Relative to raw this is +12 fixes, −2 losses and 46 ties. The descriptive five-history bootstrap interval was +3.3 to +26.7 percentage points. LongMemEval focus scored 28/60, raw 22/60 and plain links 20/60. That is +7 fixes, −1 loss and 52 ties versus raw. No independent group interval is available. Cross-application is informative. Wide scored 21/60 on LongMemEval, one below raw, and focus scored 28/60 on LoCoMo.

The [offline stage audit](trace_reserved.json) found 42 fully marked LoCoMo inputs in wide, up from 26 in raw. Of 16 newly complete cases, nine changed from wrong to correct. Among 26 already complete cases three improved and two regressed. The reader still failed 14/42 with all marked turns. On LongMemEval, complete marks rose from 33 to 35. Of those 35, the focused reader failed ten. Twelve other LongMemEval questions lacked one or more marked occurrences in the as-of source and one had no marks. All 60 count.

### Regression review

* One LoCoMo response gave a preceding Friday event date based on a Monday report. The marked turn was an unrelated preceding message. The next source turn explicitly said the event happened the previous Friday. The reference used Monday. Keep this as a scored loss with a likely reference issue.
* A second converted an ambiguous weekend phrase to an unjustified range despite the annotation leaving it unresolved. The additional precision caused an error.
* The LongMemEval loss merged a suggested provider with a subsequent service visit. The two records shared a street. They did not establish that the same business performed the service. The response added an unsupported name.

The [post-evaluation slices](slices.json) show a serious gap. LoCoMo category 1 was 0/13 for both raw and wide. Of those 13, ten retained only part of a marked evidence set, two retained all marked turns, and one had a source gap. LongMemEval improved by three each on temporal and multi-session questions. Updates stayed at 10/13 with one fix and one loss. Preferences stayed at 0/3. These are small exploratory slices. No labels were used for routing.

## Follow-up on missing set members

After observing the transfer failures, run an explicitly exploratory follow-up on additional questions from the five original development histories only. Draw five questions per history by hashed order from a text-only screen for plural cues or counts and a uniquely named conversation participant. The heuristic can include questions that are not enumerations. Use no category, answer or marked turn for retrieval or inclusion. Compare raw and wide with a chronological view of every report from the named participant including their captions. The wide and speaker-history arms use the same instructions. Repeat the three arms. This tests whether losing other perspectives and introducing a whole history of distractors outweighs potential gains from more witnesses. Do not change the frozen methods, primary scores or other histories in response.

## Confirmation sensitivity

[Shared verdicts](shared_reserved.json) were valid in all three independently ordered passes over 400 distinct judgement prompts. Fifteen split votes occurred. The LoCoMo margin was +11 answers instead of +10. The LongMemEval margin was unchanged at +6. Plain linked retrieval tied raw on LongMemEval under this grading rule. Keep the original scores as primary.

## Speaker-history diagnostic

On 25 further development questions selected by a plural/count wording heuristic, raw scored 7/25 twice. The wider timeline reached 13/25 and 14/25. The named speaker's whole diary reached 16/25 and 15/25. Both diary runs preserved every correct raw answer. This exploratory sample reuses five development histories. It cannot replace the registered transfer result or isolate why removing the other speaker helped.

The new scientific question and controlled tests are recorded in [the mechanism study](MECHANISM.md). The earlier experiments and their decisions are retained.

## Fixed reader development and literature check

The pinned Qwen3 4B reader and Qwen3.8 27B judge completed 240/240 development slots. [Single verdicts](fixed_dev.json) for raw, linked, Gemma brief and Gemma brief plus sources gave 9, 13, 16, 16 out of 30 on LoCoMo and 16, 18, 16, 17 out of 30 on LongMemEval. [Three shuffled passes](shared_fixed_dev.json) split on 3/199 distinct grade inputs. See [leaderboard](LEADERBOARD.md) for every repair and loss, [offline trace](trace_fixed_dev.json) and [commands](NEXT.md). Keep all four arms on the reserved panel. The [prior art review](RELATED_WORK.md) shifts the novelty bar from generic distractibility to a prospective test of specific erroneous operations and their transfer.

The Qwen numerical probe stalled after 64 of 3,264 requests with no completed result. Restarted the same immutable job with protocol_worker.py. Only syntactically impossible characters in the artificial response languages trigger early failure. The worker never feeds back a correction. Count each such output as wrong. The conversational sampler is unchanged. This operational difference limits cross-reader comparisons.

## Replication and falsification

On the [matched 128 prompt subset](luna_twin.json), GPT-6 Luna reached 128/128, Gemma 109/128 and Qwen 10/128. Qwen produced 118 invalid replies on this subset and [2,966 invalid replies out of 3,264](mechanism_r.json) overall. All its balance answers failed format. Its [forecast](forecast_r.json) has undefined AUC. The small positive interaction is uninterpretable. The Qwen worker often saw W, E or T as its first illegal integer-response character. No reasoning diagnosis follows. OpenRouter returned openai/gpt-6-luna from provider OpenAI in all 648 scored calls. The server returned a model alias. Its weight revision and sampling implementation cannot be pinned. All external requests used generated experiments.

The [new Gemma numerical stories](scope_g.json) yielded a smaller interaction of +5.47 percentage points with interval −3.52 to +14.45. The scope reminder lost 6 net near answers to arithmetic guidance. The status-versus-owner prediction held directionally but [the forecast](MECHANISM.md) failed its calibration gate. The primary code-choice harness reached 629/768 against 360/768 (+295, −26), and separate binary decisions reached 741/768 (+393, −12). The latter scored 384/384 on stylized dialogue and 357/384 on fields. The [non-numerical test](setscope_g.json) gave 220/640 direct, 218/640 using a complement of free-form answers (+189, −191) and 630/640 with binary action decisions (+412, −2). Action answers often named a person. The [pre-answer warning](warning_g.json) reversed sign on sets. The next experiments control the output vocabulary and the number of operands.

[Metadata swaps](swap_g.json) changed the balance with the game facts held constant. The date penalty was 31.25 percentage points. The owner penalty was 9.38 points with an interval spanning zero. [Exploratory decomposition](attribution.json) showed 20 other-fee balances on the 57 date conflicts where both direct questions were correct. The same file checks that accepting equations ending in the right result on the numerical stories recovers 36 answers. The registered score is unchanged.

On [Luna](revisions_luna.json), grouping 48 arrival-order questions by reference fixed three mistakes and lost none. [Gemma](revisions_g.json) got zero of 24 direct totals in each layout. Folding versions and asking for a set gave 7/12 exact totals on the shared final states. Test per-record decisions on new blocks. On the [equal-total Gemma trial](partition_g.json), the full-context one-to-two decline of 33.75 percentage points was smaller than the clean decline of 63.75 points. Reject the specific interaction prediction. Binary decisions plus subtraction gave 316/320 against 196/320 (+121, −1). The [Luna screen](partition_luna.json) had perfect balances and decisions on 32 scenes. The [Luna set controls](states_luna.json) tied at 31/32 for both separate binary predicates. See [the protocol](MECHANISM.md), [runtime receipts](runtime.json) and [commands](NEXT.md).
