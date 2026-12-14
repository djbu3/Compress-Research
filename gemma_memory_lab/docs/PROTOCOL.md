# Evaluation protocol

## Objective and tracks

Maximize independently verified answer correctness. Keep full benchmark scores and
per-question repairs/regressions. No token/storage/context budget, monetary cost,
latency or efficiency term is part of optimization. Operational limits imposed by
the actual server/hardware must be recorded separately; incomplete output fails.

Maintain three distinct model-role tracks: Gemma 4B memory with a fixed reader;
Gemma 4B for all inference roles; stronger-role diagnostic comparators. Do not merge
their scores. A model called `gemma-4-31b-it` is not the requested 4B model. Pin the
actual checkpoint configuration, revisions, serving template, and receipt.

## Baseline identity

The reference handoff includes several incompatible pipelines. The README-era
gpt-4o-mini mnemo scores, E4B DPO + mini-reader + GPT-5-judge scores, GPT-5-reader
scores, and today's mini-judged decomposition scores are separate conditions.

Every new comparison uses identical planned qids and a frozen judge model+prompt.
Rejudge stored campaign answers under that protocol. Do not import campaign_score
as matched baseline_score. Canonical prompt files on the user's machine may replace
the email-extracted templates only in a new, explicitly rejudged experiment.

The kit's fresh brief path does not automatically reproduce the original extractor,
bank production, retrieval, prompt assembly or reader. Reproduce the original with
its actual checked-out code before treating this new path as the same method.

## Data boundaries

Memory construction receives source conversations and timestamps, never benchmark
questions, reference answers, has_answer, answer_session_ids, rubrics, or category
labels. Inference receives only the question, optional question date, bank identity,
and permitted source-derived evidence. Gold and rubrics are passed only to judging.

Manual/oracle evidence substitutions are offline diagnostics with a separate label.
They may reveal the stage's recoverable ceiling but are not deployed QA scores.
Source-provided image captions are allowed when the benchmark protocol permits them;
never substitute answer labels or hidden annotation search queries for visual evidence.

## Splits and exposure

Group by source conversation/family and keep variants sharing sources together.
The current handoff's full LoCoMo/LME runs occurred before its final split freeze.
Those histories are retrospective development evidence. A newly written SPLIT.json
does not remove that exposure. DPO training-source overlap must be audited separately.

The supplied split command pins normalized question content and source grouping. The
runner checks data and split checksums, disjoint qids and groups. Legacy explicit
qid lists remain retrospective, and grouping still needs an independent audit.
LongMemEval's source adapter conservatively joins all shared sessions, including
filler; if one connected component results, create a new audited dataset rather
than assert independent question-ID folds.

## Failure accounting and repeats

One row is required per planned qid. Inference errors, empty/reasoning-only outputs,
truncated responses, malformed JSON, missing banks, and judge errors cannot vanish.
Some configuration/data failures abort before calls; they produce no score. Per-item
failures count zero in the operational rate and invalidate a completed-score claim.
The successful-only rate is separately labeled. Error rows are not silently rerolled.

At least three repetitions of promising development comparisons give a useful
sensitivity check. Report every repetition and median, but do not treat repetitions
as independent datasets. Seven flipped labels among 85 questions is not a +/-8pp
confidence interval. Freeze intermediate outputs to distinguish decomposer, reader,
and judge variance. For paired uncertainty, resample whole source groups and disclose
the small number of independent groups. The built-in interval is question-weighted;
do not label it an equal-history estimate.

## Evidence checks

Measure source sufficiency, bank preservation, complete retrieved evidence, faithful
brief transmission and final answer correctness separately. A matching gold string
does not establish a complete evidence set. Exact quotes establish source linkage,
not entailment, correct identity, update validity or completeness.

The ledger's model verifier can make mistakes. Review a blinded sample of its accepted
and rejected claims, fixes and regressions. For counts and totals, verify set membership,
scope, duplicate identity and modality before trusting deterministic arithmetic.
Distinguish unknown from zero and partial evidence from a complete inventory.

## Selection, confirmation and reporting

Tune on development material; freeze a finalist and use new source-disjoint material
for confirmation. The campaign CLI refuses a multi-cell holdout sweep. The file name
"holdout" is not a guarantee of unseen provenance. Do not adapt to confirmation labels.

For each benchmark report model roles, bank producer, judge hash, qid denominator,
operational failures, paired fixes/regressions, repeat results, group uncertainty,
source exposure and any exclusions. A best observed score means best among the tested
configurations under that panel and protocol. No globally optimal harness is claimed.
