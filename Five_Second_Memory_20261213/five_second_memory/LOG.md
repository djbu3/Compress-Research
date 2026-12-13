# Private laboratory notebook

2026-12-13 UTC. This is the work of AI coding and reading agents. No human has audited the study. All Git history stays local. Follow [the supplied Rosić procedure](https://gist.github.com/vukrosic/adebcb54790ad2ad040827cc7163b85d). The goal is a test that can reject claims about complete delivery of multi-record evidence, with no forced storage loss. No answers are generated.

## 12:13 — Prior and cost

Read the procedure, previous lifelong_math and writer_loss reports, real grade and intervention tables. They show a writer loss predictor can score well at imitation while missing complete evidence. Ranking changes alone can displace previously sufficient evidence. The next environment must check both storage and delivery. Older results are exposed. RECON and DBRR already address graph-derived proof generation and evidence-set expansion. Length, a repeated name, schema shortcuts, easier date matching, or candidate count can explain a substantial apparent gain.

Only local single-threaded CPU runs, no paid API, rental, large-model training or publication. Planned ceiling 1 CPU hour for the synthetic search and analyses, 15 CPU minutes for archive and transfer work. Expect seconds per job. Smoke tests time out at 7 seconds. The larger holdout will be split into resumable batches. Keep initialization and compute timing separate.

## 12:18 — First smoke and controls

Setup 0.92 s. The six-method tiny smoke took 0.94 s. All positives passed a development-specific declarative lookup. It will be a separate ceiling control. Do not claim a free-text win from solving the known query templates. Test new wording and real questions separately. Prior to scoring, fixed later-object links within event groups and duplicate neighbor admissions on code inspection. Planned gate work roughly 15 seconds total on one local CPU across jobs limited to seven seconds each.

## 12:20 — Reviewer correction

The first reader identified date-boundary bleed in the old adjacent-pair baseline. Fixed both directions of the edge mask and added a three-record regression test. All old scores retired in scores/retired/v1, including otherwise unchanged branches. The first smoke, checks and four gate jobs took under nine seconds in aggregate excluding setup. Also split decode timing from instrumentation, cleared the tokenizer memo per construction, strengthened the no-invention and stream-part guards, and permuted demand classes during leakage checks. Add the explicit development paraphrase parser as a second schema ceiling and calibrate the flat families on separate gate seeds. Budget 35 seconds, one thread.

## 12:21 — Second review

Four gate jobs passed. Pooled development BM25 complete at 80 was 31.25% against 1.25% random. Exact atomic ceiling for multi-hop was 100%. Classical calibration tested query weighting, restart, redundancy, expansion depth and feedback settings across two calibration histories and wordings. Explicit paraphrase parser solves the tiny diagnostic. Reviewer identified a risk from future rankers mutating token charges. Existing code did not do this. Preserve protected costs and documents before invoking any engine, test manipulation explicitly, rerun and retire pre-hardening results. Budget another 35 single-thread seconds.

## 12:24 — Gate clear, plan lexical round

Third independent code pass found no remaining blocker for the controlled claims. Exact scripts are in gate.sh. Rechecked calibration winners after immutable-cost change. Begin 19 directional lexical tests under plans/lex.tsv. All contrasts use zero parameters and identical observations. Anticipated total under 45 CPU seconds including the matched references. No adaptive tuning against the other histories.

## 12:25 — Lexical outcome and graph test

Nineteen contrasts consumed 11.33 s in the development process, plus the smoke batch. Stemming gained five points over content BM25, entirely outside multi-hop. All 19 retrieved zero complete multi-hop demands at 80. This rejects the idea that shallow morphology alone addresses joint support. Next test the graph one receives by excluding explicit anchors from candidate-to-candidate edges, and compare arbitrary, name-only, directed, degree-preserving and residual-demand interventions. The prediction sign and endpoint are in plans/bridge.tsv. All methods have zero fitted weights. Same stored text, ranking universe and cutoffs. Time budget 35 s single CPU plus 10 s of smoke jobs. Fallback to a lexical ranking must be charged and included. Stopping means the full two-point criterion in beat.py.

## 12:27 — Graph diagnostics

Name edges reached a few complete multi-hop groups. Masking query terms then ranking by remaining query mass raised multi-hop by 2.50 points vs name-only linking. Degree-preserving target shuffling removed 3.75 points. Allocating two continuations rather than one decreased temporal support by 13.75 points. Most graph tests did little. A simpler possible explanation is a misplaced seed. Rewording alters the first ranked person or relation, so extra neighbor slots are wasted. Test text-only initiation separately from allocation. All methods below compared on identical documents at zero fitted weights. Plan 40 CPU seconds including debug. No hidden data. Primary advancement requires the registered complete-recall rule.

## 12:30 — Counterfactual program test

Directed message interpretation scored well on four development histories. Both ordinary topologies admit an algebraic shortcut at the terminal. Deposit a narrow check before looking at the order-conditioned scores. The 14 probes include mathematical and diagnostic controls. Equality claims are exact, O04 compares output-field equality with person equality, O11 permits a loss of at most five points. O13 uses the same stored model and an inference-time order correction, not an additional trained feature. O14 compares a 128-token common prefix against the same hidden policy at 128. Only dev data and training weights may be used for these hypotheses. See order/LOCK.md.

## 12:32 — Route and collision results

Observed date deferral improved the temporal outcome by 22.50 points over immediately using the clock signal. It reached 44.69% overall on four histories. Following the named endpoint also cleared two points over restricting sources. Replicate date deferral, accurate direction, two link traversal, stronger lexical controls and simplest leading combinations, plus the ordering experiment. Plan roughly 65 one-thread seconds, 12 independent histories. The first collision probe verified forced reversal analytically by checking every reverse path. Replace its constant readout with the actual support predicate for every choice and rerun to provide explicit measured rows. Preserve the original outputs in order/initial. Check trigram distinguishability after the unexpected equal bigram scores. Adaptive value and inference thresholds will be studied separately.

## 12:33 — Matched intervention after replication

Wording collisions replicated. For 104 common anchor pairs on 12 graphs, the mirrored questions have identical one-gram and two-gram counts but different three-gram counts. The smallest unions on the ordinary graphs cost 102–113 tokens. Reversing both steps preserves the terminal entity in all cases before rewiring and 21.81% afterward, weighting graphs equally. Full witnessed support falls to zero on forced reversal. Hidden and phrase models both sit at 50% at 80. A conditional action-order rule resolves that ambiguity on this exact mirror set. Question arises whether the large-context benefit is particular to marginal aggregation or a result of trying multiple plausible programs. See the 12 frozen comparisons in plans/posterior.tsv. Estimate 25 seconds of development CPU plus 65 seconds for replication, each implementation limited to 6.9 seconds per batch. Predictions of losses are marked with a minus suffix.

## 12:35 — Closed-pool check

All 100 exact-vs-enumeration sanity tests passed. The development comparison shows a small disadvantage of optimizing the predicted linear objective instead of serving a list, and a tie with nonlinear weights. Preset order correction increased mean by 3.75 points. Replicate all mechanism contrasts because adaptive discovery has already seen the earlier linear marginal crossover on this replication split. The independent test is the final split. Estimate 30 seconds of CPU time. No new tuning. For natural-language transfer freeze the best text-only candidate, route:defer, with identical traversal code and a base-score adapter. Its replication gain was +6.56 points over the dated traversal and +18.65 over content BM25. Mark the score-source change explicitly. A structured-program parser cannot fairly run on the unparsed natural corpora.

## 12:36 — Validation decisions

The simple linear list reached 91.04% at 80, compared with 91.15% exact on replication. Nonlinear order cue reached 98.85% over 96.25% top. At 128 the linear list reached 95.62%, consistent with the earlier large-budget gains needing alternative routes. Freeze comparisons in FINAL-LOCK.md. Transfer code for the text policy is copied verbatim, with two extra controls. Rerun on six exposed and 32 invented smoke questions first with seven-second timeouts. Estimate 2–3 s per debug command and 20–70 s for validation if tests pass.

## 12:39–12:43 — One frozen validation and analysis

Locked transfer and final protocols before scoring. Natural jobs completed at 12:37. All 47 synthetic entries passed the 3.65 s smoke. Opened the one synthetic validation at 12:39:42 UTC, wall 73.66 s. The diagnostic replicated on all 160 eligible pairs. The proposed role cue did nothing on the ordinary shifted data. Route deferral helped the synthetic clock subset, while the natural controls did equally well at the main endpoints. The list and inclusion-mass variants tied. The first table script hit a missing linear128 output column in its mirror summary. Added the omitted field to analysis only. No original score or ranking changed.

Exploratory breakdowns of the saved rankings show one-hop questions dominate the gain from legal alternatives. A code reviewer independently identified an inoperative order cue under the changed vocabulary before reading validation scores. Check all archived top prefixes against direct text and do a clean development replay before release. Planned 45 CPU seconds, no new methods, no regeneration of held-out rankings.

## 12:44–12:51 — Integrity and release

The held-out text reconstruction verified all 44,160 top lists and the 6,688,547 characters actually emitted at 80 tokens in 4.64 seconds wall. A new working tree reproduced all 60 comparison files on the gate and smoke data. The re-trained linear model exactly matched its arrays and 320 item traces. A private projection of the prior writer archive also passed the LoCoMo replay smoke on six development questions per memory and 32 invented MuSiQue pools. No changed outcomes or additional final scorings. Node exercised the interactive renderer over all 111 positions. No full browser screenshot inspection was performed.

Decision after both validations. Drop the special date and role repairs as general deployment candidates. Keep the list and inclusion-mass decoders as co-leading typed controls. The narrow conclusion concerns whether the retrieval score can reveal an order decision. Prioritize a fresh paired evidence audit before allocating larger compute.
