# Evaluation and execution record

This is a private follow-up to the mathematical study. Its frozen design, estimator and blind checks are in [the scope](design/LOCK.md), [model definition](design/TRAIN.md) and [reader protocol](design/BLIND.md). The calibration prompt had to change. The original hashes identify the archived first version. [Turn length](design/MECHANISM.md), [fact-level prediction](design/FACT.md), [proposal transfer](design/PROPOSALS.md), the additional [primary delivery audit](design/FINAL-AUDIT.md) and filtering after retrieval are explicitly exploratory. No earlier research directory was edited.

## Comparison

The archive provided 38 development sessions in histories 26 and 30 and 202 updates in 42, 43, 44, 47, 48, 49 and 50. The comparison includes 1,001 positive demands and 334 concrete negative foils. Prior research had already exposed these histories. This is retrospective evidence. No QA outputs were generated. Question-conditioned oracle computations occur only in the diagnostic code after construction. No benchmark question, answer, evidence label, support ID or discarded earlier text is supplied to the constructor, loss model or admission score. No question data were used to train the synthetic generator.

The 4B writers originally generated all event and atomic lists one session at a time. We reused those exact outputs. They are independent alternatives. There is no rewrite of prior records. Each new policy starts from its own stored state and an incoming session, appends its event list and selected additions, and discards unchosen material. Report dates are factored into reversible headers. Every selected line, separator, date, speaker and newline is charged. Retrieval expands the dates again. Long lines use the earlier deterministic split only for delivery. Source turns can contain references to missing antecedents. Appending a correct turn also leaves an erroneous event in place.

| Arm | Online operation |
|---|---|
| E0 | Event draft only |
| Atomic, Raw, Joint | Atomic writer, normalized source, or full event and atomic union |
| E1 | Prioritize missing names, dates, quantities, roles, negation and modality with fixed lexical rules |
| E2 | Independent 8B marks each original turn against the event draft with two preceding turns for context. Append only flagged turns |
| E3 | Predict those omission marks using 788 development turns and the observed session draft |
| Pre | Fit without draft features. The implementation still builds the draft for storage |
| E4 | Mix development data with graph examples using two thirds and one third of the training weight |
| E5R, E5 | Add 18 more ordinary or adaptively targeted graph histories respectively at the same total synthetic weight |
| Pre5, Graph | Adaptive source-only features or purely synthetic seed training |
| E2A, E3A | Screen independently generated atomic sentences against the source and draft with the 8B checker, or distill its decisions on 1,232 development proposals |
| AtomExtra | Add atomic proposals by lexical novelty without an online check |
| novel, short, shuffle | Raw turn novelty, shortest first, deterministic pseudorandom priority using seed 91 |
| Long, Unpriced | Buy the longest affordable turn first, or remove the price factor from E3 |
| Mass, MassRisk | Count distinct content terms in each turn, or multiply that count by E3 probability |
| Prop, Absent | On atomic proposals use graph-trained five-feature omission probability, or raw number of missing content terms |

The principal allowance is half the session draft in serialized tokens. Additional allowances are 25% and 85%. The suffix all instructs a method to append every positive verifier mark with unlimited growth. The other methods buy complete candidates while they fit, by score divided by the square root of marginal tokens plus eight, breaking ties by position. Long and Unpriced use their raw rankings. All additions retain their original relative order. Scores are computed once per session. There is no global cap, future session reservation or background ledger. [Actual spend and unused capacity](tables/maintenance.csv) distinguish equal allowance from actual use. Sixteen seeds, 91–106, give an auxiliary random-policy comparison on full storage and dense delivery only. Random storage averaged 8,407 tokens, full preservation 66.70% with 0.52 points sample standard deviation, and dense delivery 49.31% with 0.35 points. These are seed variations on the same conversations.

The trained module is L2 logistic regression on standardized lexical, role, length, position and overlap features with a fixed penalty of five on slopes. The event generator and 8B checker remain frozen. The principal predictor observes what the draft already says before the incoming source is discarded. The Pre arms remove all draft features from scoring. A raw target is whether at least one concrete detail is absent, distorted or incomplete. A synthetic turn is positive if any of its explicitly rendered graph claims is judged lost. The two populations have different label definitions and noise. These are imperfect operational labels for p(loss). See [coefficients](models/E3.json) and [features](src/risk.py).

## Synthetic loop

A seeded procedural generator produced 90 three-session trajectories, including matched ordinary and adaptive variants, and 6,480 total turns split into 36 seed, 18 ordinary extension, 18 adaptive extension and 18 transfer histories. The real frozen event writer received only conversational input. An 8B checker evaluated each rendered proposition against the corresponding report. Each cohort stored its writer prompts, drafted text, check inputs and judgments. Ground-truth graphs determine which propositions were expressed. Entailment still requires judgment. [Graph construction](graph/README.md) and [integrity checks](graph/checks.json) document the templates and targeted sampling.

| Pool | Sessions | Claims | Flagged missing | Rate |
|---|---:|---:|---:|---:|
| Seed | 108 | 1,674 | 234 | 13.98% |
| Ordinary extension | 54 | 832 | 100 | 12.02% |
| Adaptive extension | 54 | 848 | 114 | 13.44% |
| Transfer | 54 | 833 | 236 | 28.33% |

Every third seed history was held out internally to estimate mean missed-claim indicator times one minus predicted turn risk by claim kind. Attribution, travel and relations had the largest residuals. The generator adjusted the frequencies of the kinds it could vary, while place and travel scaffolding remained fixed. Equal numbers of sessions have slightly different claim counts. The transfer split used other identities and templates. Its checker output was computed in the first GPU wave for efficiency. No transfer labels entered adaptive sampling or primary fitting. Secondary diagnostics followed inspection of the distribution shift.

## Evidence and retrieval

The inherited panel contains alternative complete paths of required atomic propositions. Each carries supporting and incompatible groups of records. Evidence reviews are models' semantic judgments. Copying a judgment is permitted only for the identical text of every member of an ordered witness group. Remapping requires all members, and a conflicting group defeats the affected premise. A separate sufficient path can still pass. A new state can assemble complete premises from both writers. Inferences requiring a new combination of partial groups within one premise may be missed, and strings can change meaning in new contexts. No hashtags, similarity scores or record IDs can create a positive decision. The audit does not certify all 1,001 demands independently from scratch.

Scoring uses whole retrieved prefixes at k = 1, 3, 5, 10, 20 and 128, 256, 512 or 1,000 Qwen tokens. Every record is charged in its delivered form. Full grade, fractional support, contradiction and all prefix grades are saved per question. Lifetime grades start at first eligible source support. They use only admitted records available by that update and eligible paths. An append-only store may lose unopposed support through later contradictions. Negative foils have separate scores. The seven-history averages and 20,000 paired bootstrap draws use seed 9101.

The primary ranker constructs overlapping pairs within each report date, retaining isolated records. BM25 uses k1 1.5 and b .75. The original question alone ranks them. A fixed FP16 MS MARCO MiniLM-L6 reranker scores the top 32. Lower entries remain ordered lexically. Expand in order, deduplicating positions. Rebuild the index from the actual stored snapshot each load. It stores no vectors. The dense check uses E5-small-v2 with 384-dimensional FP16 singleton keys charged to each stored record. Caches are lookup accelerators for exact text and model scores. They expose no extra candidates to the ranker. The [raw codec](src/raw_codec.py) independently restores and compares the speaker-switch stream. Matching the earlier strong retrieval settings reproduces the three control scores.

## Verifier reliability

Two independent AI readings agreed on binary survival for 152 of 160 synthetic claims. The checker agreed with these readers individually on 135 and 131. On 40 agreed failures, a further reader reviewed actual repaired reports without method names. E1 resolved 16, E3 nine, E5 and E5R ten each, graph-only 13 and Long ten. The reader had worked on the generator. Judgments are blinded to the policy with prior exposure to the task. The eight disputed claims were tracked separately. Direct source selection on all 236 transfer flags increased from 18.22% for E3 to 30.51% for E5 and 30.93% for E5R. Selecting the right source turn is a targeting diagnostic. It does not ensure complete meaning in context. See [direct readings](tables/direct.csv) and [capture](tables/synth.csv).

| Real audit | Checked | True positive | False positive | Missed | True negative |
|---|---:|---:|---:|---:|---:|
| Raw turn needs repair | 42 | 11 | 9 | 5 | 17 |
| Atomic proposal is a grounded addition | 42 | 16 | 24 | 1 | 1 |

The revised atomic checker marked 5,572 of 6,083 comparison proposals positive, including all 20 sampled duplicates and four of five unsuitable proposals. The atomic loss predictor reproduced those marks at AUC 0.833, yet scored 0.376 against the small independent reader sample. The raw score was 0.735 against all comparison marks and 0.428 against the 42 independent readings. These small samples cannot estimate stable population AUC. Treat E2, E2A and their students as imperfect policies. Label imitation is especially misleading here.

The independent primary pair E5 review agreed on support for 26 of 28 uniformly sampled deliveries, with one disagreement in each direction, and 17 of 19 additional changed outcomes. Dense audit agreement on the same uniform questions was 26/28 for E3, 25/28 for E5 and 26/28 for E2A. Changed-outcome agreement was 7/10, 8/9 and 20/21 respectively. These are overlapping samples and manual-style readings by separate AI agents. No human adjudicator or external answer key validated the readings. The grades in the grid were never edited using audit outcomes. Small policy differences remain uncertain. See [all audits](tables/audit.csv), [confusions](tables/confusion.csv) and the packet-level notes under audit.

## Costs and failures

The personal GB10 ran the same 4B FP8 writer on 270 synthetic sessions, consuming 151,825 prompt and 47,681 output tokens. It reused the old 480 real writer generations. The independent Qwen3-8B-FP8 produced 12,534 real and 4,187 synthetic one-token labels with 14,081,497 and 1,976,401 input tokens respectively. Of these, 13,006,736 and 1,780,576 prompt tokens were reported as served from cache. These counts exclude calibration fixtures and a failed first version. [Work by pool](tables/work.csv) records every retained call and time share. Training and comparison-time diagnostics charge no online checker to E3–E5. An online E2 would have to perform the actual checks at each update.

The primary replay requested 2,144,160 logical question–pair scores. Historical exact cache hits accounted for 1,491,364. Deduplication across methods reduced the remainder to 298,148 new scores, 21,444,732 cross-encoder tokens and 63.60 s of batched scoring. A separate 1,456 live requests consumed 2,850,095 tokens. All 1,456 delivered the same 256-token prefix as the cached run. The whole CE script took 89.20 s including timing, with observed peak process RSS about 1.66 GiB. GPU allocator and CPU timing details are in [the cost log](tables/rerank_cost.csv), [live calls](tables/live.csv) and logs/. The shared model weights are deployment prerequisites, excluded from per-conversation bytes. The 8B worker and writer each had a configured 6 GiB KV cache. Total accelerator memory high-water usage was not measured.

The first 1,738 raw labels were constant. That worker was stopped, outputs and interim models quarantined, and multiple-choice examples plus calibration checks added. Wave one passed six raw and four proposition controls. Its atomic rubric failed two of six and produced no usable atomic scores. The revised atomic rubric passed five of six in wave two, followed by poor actual precision. Approving its use for a stress test does not establish semantic validity. A transfer cache copied before the final batch first failed a completeness check. It was refetched at all 833 rows. Initial filtering diagnostics had a missing argument, a rank tuple unpacking error and a dictionary iteration error. The corrected run verifies exact rank-prefix identity. Only completed runs feed the results.
