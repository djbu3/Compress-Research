# DGX Spark research log

## 2026-12-14 · Development study 1

Rebuilt a prior private question panel by hashed IDs, with six questions from each of five LoCoMo conversations and 30 LongMemEval-S questions. Its sampling history is uncertain. All development observations are retrospective. All answers and grades were generated afresh. The question-date cutoff was applied before memory construction. Derived values, gold, category, witness flags and evaluator outcomes were excluded from the source writer and benchmark inference. Linked memories add occurrences within one conversation, retaining the original speakers, captions and dates without synthesizing profile updates.

Hypothesis: bringing an adjacent reply into context should recover event identity and missing members. Compare raw BM25 top ten, expanded replies grouped by session, and straight relevance order at matched cardinality. Reader, question order, seed and independent grading were identical. [Results](RESULTS.md) and [commands](NEXT.md).

On LoCoMo, all marked turns became available for eight additional questions. Six became correct. On the 14 questions whose marks were already present the model improved twice and regressed once. On LongMemEval, neither of two newly covered questions became correct. Of 21 already covered, two regressed. One answer replaced an explicit preference with a restatement of the question. Another omitted a calculable fare difference. The one improvement involved abstention. One source gap and three cases without marked witnesses remain in the denominator.

Marked evidence does not guarantee semantic sufficiency. One anonymized reference requires a name absent from the marked turn. A model can also fail with adequate evidence. Two reported values for the same mortgage were available in both prompts, but Gemma returned the earlier one. Elsewhere a relative date was anchored on the report day, and a supported pair of visits was named without giving the requested count. A terse abstention was accepted for some items and rejected for another. Reference-based grading is a measurement with possible errors.

## Follow-up design

Separate the reader instruction, date rendering and order effects. Test a perspective filter and retrieval over attributed statements, and compare a Gemma brief with direct reading. The first order-only process was interrupted after a batch of 32 with no completed output artifact. Its full 60 examples were requeued with a decoder guard that fails repeated patterns. Repeat the raw and linked conditions under the guard. Do not use any partial batch as a score.

Before those results, freeze [120 additional question hashes](../../spark_e4b/reserved_ids.json). The five remaining LoCoMo histories and a 60-question LongMemEval panel were selected without using scores. Exclude all direct normalized full-session duplicates across development and reserve. This left 1,498 distinct session texts in development and 2,542 in reserve, with 155 prospective questions rejected. Earlier source audits and the connected LongMemEval corpus preclude a blanket claim of unseen natural data. Use independently generated counterfactuals as a distinct check.

## Repeat and training decision

Under the decoder guard, seed 18 raw and linked were again complete, yielding 7/30 vs 13/30 on LoCoMo (+7, −1) and 16/30 vs 15/30 on LongMemEval (+1, −2). The only flipped grade between repeats was a linked LoCoMo response about the month of an event. Repeats measure execution sensitivity on the same questions. The new [paired aggregates](repeated.json) use one repeat per comparison.

Gemma frequently produced different answers under the two source presentations, including giving an unsupported abstention despite the personal fact being present. Hypothesis: a learned choice between the two freely generated answers can improve verification of updates and uncertainty. Freeze the two answers, use perspective-filtered reports, compare both option orders and select by their antisymmetric A/B logit margin. Test the base model and a supervised rank-one correction to two output rows. The training set contains 192 generated scenes, each represented in both choice orders, seed 41079. No benchmark item or grade teaches the adapter. Natural comparisons use the actual predictions from the seed 18 repeat. Reuse each selected answer's own independent grade. The separate labelled two-choice diagnostic is not a free-generation benchmark.

## Prospective mechanism test

The pair chooser has a hard bound on these development predictions. Even an oracle choosing correctly whenever either seed 18 answer is correct could reach only 14/30 and 17/30. To address joint failures, test a new source-derived calendar representation that resolves unambiguous relative dates per utterance and lists distances between candidate event dates. The model must identify the relevant pair. Compare on development against the same perspective-filtered reader, and on synthetic tasks against direct generation. Never pass a latent duration or a marked evidence selector to this calculation.

Freeze two free-response representations, plain and calendar, on an additional test of 128 new narratives in 64 pairs. Use seed 568832, different wording, owners, inventory, quantities and years. No question or result has been drawn for these stories yet. Use strict normalized full-string equality. The four families are elapsed time, inventory after gifts, corrections scoped to one attribute and insufficient evidence. Treat the paired design and repeated templates as limitations. No result changes either method on this set.

## Supervised model experiment and brief audit

Transformers 5.15.0 on the Spark loaded the pinned BF16 checkpoint without missing or unexpected tensors. Freeze E4B hidden states h. For A and B only, use output rows wA + d and wB − d. Apply the native 30 tanh(logit/30) cap. Optimize binary next-token cross-entropy plus 0.1 times squared norm of d using 32 full-batch AdamW steps at 0.001, with 0.01 weight decay. The rank-one update can change a relative preference without modifying input embeddings or any other output row. Subtract the reversed-order margin from the forward margin to cancel additive position bias. [Results](RESULTS.md) show a large gain under matched templates. The unlabelled benchmark selector is a separate test.

A [citation audit](brief_audit.json) checked simple bracketed integer references. Among 520 distinct item/citation pairs, 519 referred to available records. However, one brief omitted the later amount despite the correct update being retrieved. A second dropped a denominator, then asserted it was absent. Another correctly converted a relative date missed by the direct reader. This motivates a statement register that preserves each speaker's declarative asides alongside their report date. Also test moving the current question outside a delimited archive to avoid confusing the query with a quoted report.

## Natural chooser and counterfactual error localization

Three choices changed with no grade changes. Both selectors scored 13/30 and 14/30, so keep the original model. A complete choice oracle has little room to help here. The order-only reattempt produced a real repeated sequence. Its failure counts against the operational denominator and disqualifies it as a winner.

Of 32 raw possession questions, 31 answers undercounted by one. The confounder was another speaker disposing of an item with a shared description. On completed-activity questions the reader usually repeated the initial count even after the planned event was explicitly completed. On elapsed time, adding resolved dates moved from 3/32 to 28/32. Test three interventions separately: speaker isolation, expansion of coordinated items with cautious within-speaker references, and adding local status and date hints. Test the last construction on real dialogue too, retaining other speakers as secondary evidence. The generic derived profile card is a stress condition. It improved six net answers overall while causing 15 regressions. That does not establish the safety of a global update operation.

## Predeclared natural selection and confirmation

After inspecting some development outputs and the initial grades, but before opening any additional natural panel, lock the decision rule in select_method.py. Require 60/60 valid answers and grades across both benchmarks to nominate an arm. Nominate one per suite by independently judged correct count, ties in the declared arm order. Repeat the union of nominees and the raw and linked controls. Select per suite by summed correct over the two runs, then by the lower of the two scores, then declared order. Freeze the selected names and aggregate hashes before generating reserve inputs. Compare against raw on the frozen reserve, reporting linked as a secondary control. In the fixed-reader study, keep the Qwen reader unchanged while comparing raw, linked, Gemma brief alone, and sources plus the same Gemma brief. The benchmark tracks are separate.

A development annotation caveat emerged on review. A later self-report estimated a value as close to a round number, whereas an earlier report gave an exact number. The reference expects the rounded value. A correctness-oriented method should preserve the uncertainty. No special handling or edits to gold or verdicts are made.
