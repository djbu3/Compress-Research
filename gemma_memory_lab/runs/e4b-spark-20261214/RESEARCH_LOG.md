# DGX Spark research log

## 2026-12-14 · Development study 1

Rebuilt a prior private question panel by hashed IDs, with six questions from each of five LoCoMo conversations and 30 LongMemEval-S questions. Its sampling history is uncertain. All development observations are retrospective. All answers and grades were generated afresh. The question-date cutoff was applied before memory construction. Derived values, gold, category, witness flags and evaluator outcomes were excluded from the source writer and benchmark inference. Linked memories add occurrences within one conversation, retaining the original speakers, captions and dates without synthesizing profile updates.

Hypothesis: bringing an adjacent reply into context should recover event identity and missing members. Compare raw BM25 top ten, expanded replies grouped by session, and straight relevance order at matched cardinality. Reader, question order, seed and independent grading were identical. [Results](RESULTS.md) and [commands](NEXT.md).

On LoCoMo, all marked turns became available for eight additional questions. Six became correct. On the 14 questions whose marks were already present the model improved twice and regressed once. On LongMemEval, neither of two newly covered questions became correct. Of 21 already covered, two regressed. One answer replaced an explicit preference with a restatement of the question. Another omitted a calculable fare difference. The one improvement involved abstention. One source gap and three cases without marked witnesses remain in the denominator.

Marked evidence does not guarantee semantic sufficiency. One anonymized reference requires a name absent from the marked turn. A model can also fail with adequate evidence. Two reported values for the same mortgage were available in both prompts, but Gemma returned the earlier one. Elsewhere a relative date was anchored on the report day, and a supported pair of visits was named without giving the requested count. A terse abstention was accepted for some items and rejected for another. Reference-based grading is a measurement with possible errors.

## Follow-up design

Separate the reader instruction, date rendering and order effects. Test a perspective filter and retrieval over attributed statements, and compare a Gemma brief with direct reading. The first order-only process was interrupted after a batch of 32 with no completed output artifact. Its full 60 examples were requeued with a decoder guard that fails repeated patterns. Repeat the raw and linked conditions under the guard. Do not use any partial batch as a score.

Before those results, freeze [120 additional question hashes](../../spark_e4b/reserved_ids.json). The five remaining LoCoMo histories and a 60-question LongMemEval panel were selected without using scores. Exclude all direct normalized full-session duplicates across development and reserve. This left 1,498 distinct session texts in development and 2,542 in reserve, with 155 prospective questions rejected. Earlier source audits and the connected LongMemEval corpus preclude a blanket claim of unseen natural data. Use independently generated counterfactuals as a distinct check.
