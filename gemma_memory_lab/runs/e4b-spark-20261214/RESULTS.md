# Gemma 4 E4B memory study

**Both frozen harnesses beat raw retrieval on the additional 60 questions per benchmark.** Expanding the search further helped LoCoMo and fell one answer below raw on LongMemEval. The supervised chooser improved constrained synthetic choices without improving benchmark answers. Keep the original Gemma weights for these configurations.

[Full answer leaderboard](LEADERBOARD.md) · [Experiments and failures](RESEARCH_LOG.md) · [Commands](NEXT.md) · [Frozen selection](selection.json) · [Runtime and checkpoint identities](runtime.json)

## What the hidden states add

[The layer study](DISCOVERY.md#19-which-information-is-present-at-gemmas-answer-position) uses the same frozen Gemma. A decoder at layer 30 recovered both inputs on 512/512 binary state questions, including all 34 questions missed by Gemma in that forward pass. Decoding the final state directly recovered 23 of those misses and lost one other answer. This distinguishes accessible inputs from correct use on this controlled task. The operation and the identity of the target event were specified by construction.

[In real benchmark conversations](DISCOVERY.md#20-does-the-same-approach-predict-failures-in-conversations), layer 30 predicted credit better than output confidence on both benchmarks. The effect survived a new set of questions. On the new LongMemEval panel the probe selected a correct instruction on just 3/12 disagreements and scored 37/80, compared with 43/80 from the fixed application instruction. On LoCoMo it got 4/4 disagreements and 38/80, compared with 37/80 for fixed application. Only these disagreements can distinguish selectors. The probe cannot recover any answer absent from the alternatives. No latent selector has replaced the frozen recommendations.

### External test on new histories

The [frozen BEAM study](DISCOVERY.md#22-what-survived-on-different-conversations) evaluated 160 questions from eight previously uninspected histories using a separate criterion-based protocol. Strict credit required every criterion to be met. The reader and judge were unchanged. One incomplete application response and three invalid primary criterion verdicts prevent a qualified ranking.

| BEAM 100K subset | Strict | Failed items | Repairs / losses vs recall | Valid pairs vs recall | Majority strict |
|---|---:|---:|---:|---:|---:|
| Recall | 40/160 | 1 | 0 / 0 | 159 | 39/160 |
| Apply | 44/160 | 4 | 11 / 6 | 156 | 45/160 |
| Layer 30 choice | 43/160 | 3 | 8 / 4 | 157 | 43/160 |

[Against first-token confidence](calibration_audit.json), layer 30 reduced mean squared probability error by .03577. A better estimate of the **overall success rate** contributed .04635. Its predictions of how questions differed actually worsened the score by .01119. Predicting which instruction would help contributed only .00061. A follow-up [paired training objective](contrast_heads.json) scored 42/160 on the same external questions. It also failed to beat the constant instruction on either original benchmark. See [the complete assessment](DISCOVERY.md#campaign-decision). The evidence supports keeping explicit source records and the original model. It does not support a universal neural explanation for memory failures.

## Frozen all-Gemma results

| Benchmark | Raw BM25 | One-hop links | Selected method | Selected correct | Fixes / losses vs raw | Difference |
|---|---:|---:|---|---:|---:|---:|
| LoCoMo | 20/60 | 28/60 | Wider linked timeline | **30/60 (50.0%)** | 12 / 2 | +16.7 pp |
| LongMemEval-S | 22/60 | 20/60 | Perspective-filtered timeline | **28/60 (46.7%)** | 7 / 1 | +10.0 pp |

[All 480 answers](confirmation.json) across the four arms had valid generations and independent grades. Applying the LoCoMo choice to LongMemEval yielded 21/60. Applying the LongMemEval choice to LoCoMo yielded 28/60. The LoCoMo difference has a descriptive 95% bootstrap interval of +3.3 to +26.7 percentage points over only five source histories. LongMemEval has one connected source group, so no source-cluster interval is available. The comparison is against a new raw top-ten incumbent under identical questions, reader and independent judge.

The [three-pass shared-verdict check](shared_reserved.json) gave wide 31/60 against 20/60 on LoCoMo (+13, −2) and focus 28/60 against 22/60 on LongMemEval (+7, −1). Fifteen of 400 distinct prompts had split votes. Linked retrieval alone tied raw at 22/60 on LongMemEval in this check. The apparent two-answer loss under single grading was unstable.

### Recommended configurations within the tested arms

* **LoCoMo** uses the [wide arm](../../spark_e4b/panels.py). Rank source turns and caption occurrences by BM25. Start from 16 matches. Follow two hops through same-turn captions and adjacent replies within the session. Preserve speaker, group by time, mark intervening omissions, and annotate unambiguous relative dates. Use the event-aware reader instruction.
* **LongMemEval-S** uses the [focus arm](../../spark_e4b/panels.py). Start from ten matches and expand one hop. When the question asks about personal experience, retain the user's own statements when available. Keep the full linked set for explicit references to prior assistant statements. Use the same dated timeline and event-aware instruction.
* Both use the public [Google Gemma 4 E4B IT revision](https://huggingface.co/google/gemma-4-E4B-it/tree/4ecc2ba63bcac23ba4a767fc87025b1450f84c9c) with the [verified file hashes](../../spark_e4b/receipt.json). The E4B checkpoint stores 7,996,157,418 BF16 tensor elements across all components. Serving used its text path. The independent [NVIDIA Qwen3.8 27B NVFP4 judge](https://huggingface.co/nvidia/Qwen3.8-27B-NVFP4/tree/482ca0f3832238542f8f5295dde86b5f22711d80) saw only question, candidate and reference under one [binary prompt](../../spark_e4b/evaluate.py).

### Why the outcomes differ

In the [reserved source audit](trace_reserved.json), wider retrieval raised LoCoMo complete marked coverage from 26 to 42. Nine of the 16 newly complete cases were fixes. Gemma still missed 14 of 42 fully marked cases. On LongMemEval the filter and links both covered 35 questions fully. Among those, the filter with the timeline answered 25 correctly versus 19 with the original linked presentation. Correctness depends on which statements the reader treats as evidence, how it binds them to events, and which operation it performs. Marks can also be incomplete or mistaken.

The [category breakdown](slices.json) shows the largest residual errors. LoCoMo category 1 stayed at 0/13. LongMemEval temporal reasoning rose from 3/23 to 6/23 and multi-session questions from 1/12 to 4/12. Updates stayed at 10/13. The single LongMemEval regression attached an unconfirmed business name to a service visit. One LoCoMo regression involved an unsupported date range. The other follows the source's Friday event date while the reference uses the Monday report date. Both remain losses.

## Study design and interpretation

The 60-question development panel is retrospective. The 120-question transfer panel was selected by source metadata and hashes before viewing its model results. No development question repeated. The other five LoCoMo histories and all chosen LongMemEval sessions passed a normalized full-session text overlap check against development. Prior audits, shared source families and possible pretraining exposure limit novelty claims. The scores apply to these panels. No official benchmark score or historical reproduction is claimed. The separately generated stories below supply a prospective source-disjoint check.

The [16-arm screen](screen.json) had 959 valid outputs and grades in 960 planned slots. One order-only answer repeated and disqualified that configuration. Greedy judge verdicts varied across batches. We preserved the original grades and [rechecked development](shared_dev.json) using three shuffled passes per unique judgement input. Twenty of 543 inputs had split votes. The selected improvements survived shared majority grading. The vote measures stability of one model, not independent human agreement.

| Development on the same 30 questions per benchmark | LoCoMo raw → wide | LongMemEval raw → focus |
|---|---:|---:|
| Initial | 7 → 21 | 16 → 23 |
| [Repeat](repeat_panel.json) | 7 → 20 | 16 → 22 |
| Shared majority, initial | 8 → 21 | 16 → 23 |
| Shared majority, repeat | 8 → 21 | 16 → 22 |

A Gemma-generated brief alone scored 16/30 and 17/30 on development. Giving the reader the brief plus its records scored 16/30 and 18/30. [519/520 distinct item and citation pairs](brief_audit.json) referred to available records, yet briefs omitted a denominator and a later update. Source linkage cannot establish semantic completeness.

## Supervised two-choice diagnostic

The [checkpoint reference](checkpoint.json) points to the private rank-one output update for choosing between A and B. The entire generative backbone was frozen.

| Generated scenes | Original E4B | Updated chooser | Fixes / losses |
|---|---:|---:|---:|
| [New sampled events](choice_probe.json) | 143/192 | 185/192 | 45 / 3 |
| [Changed names, years and values](choice_shift.json) | 146/192 | 183/192 | 40 / 3 |

All options scored in both orders. Each row contains 96 paired interventions. No ties or missing choices. These are explicitly labelled offline tasks in which one alternative is known to be correct. They share templates with training. They cannot establish open-answer performance.

## Natural answer selection

On the [same 60 benchmark questions](choice_natural.json), both base and supervised choosers scored 13/30 LoCoMo and 14/30 LongMemEval with no failures. The update changed three choices among 47 differing answer strings but changed zero final grades. Relative to simply using the linked repeat, each chooser tied LoCoMo and lost one LongMemEval answer. **Reject the update for deployment.** A two-choice training benefit under matched synthetic templates did not predict natural gains.

## New prospective free-response stories

The [precommitted challenge](challenge.json) used 128 new questions in 64 pairs. All generations were valid. Plain Gemma scored 96/128. Calendar-assisted Gemma scored 128/128 (+32, −0). Every change occurred on the interval family, from 0/32 to 32/32. Both arms were already perfect on the 96 inventory, revision and insufficient-evidence items. Four authored templates cannot establish unrestricted generalization.

## Fixed reader comparison

The fixed [Qwen3 4B Instruct 2507 FP8](../../spark_e4b/reader_receipt.json) role reads each arm. Gemma writes the brief in the last two alternatives. The independent Qwen3.8 27B grader is unchanged.

| Reserved panel | Raw | Linked | Brief only | Brief with sources | Best single pass vs raw |
|---|---:|---:|---:|---:|---:|
| LoCoMo | 21/60 | **30/60** | 28/60 | 29/60 | +9 / −0 |
| LongMemEval-S | 28/60 | 24/60 | 23/60 | **29/60** | +5 / −4 |

The [single-grade comparison](fixed_reserved.json) has all 480 judgements. Under [shared majority grading](shared_fixed_reserved.json), linked LoCoMo scored 31/60 versus 20/60 raw, but LongMemEval brief plus sources tied raw at 29/60. Linked source records are the best-supported fixed-reader choice on LoCoMo. There is no robust new winner on LongMemEval. These are comparisons within track, with the same questions and judge. The fixed-reader alternatives were evaluated together, so their best row is descriptive.

## Which discoveries changed the recommendation?

The [mechanism study](DISCOVERY.md) tests what happens between retrieval and the answer. [Predictions](MECHANISM.md) and [closest literature](RELATED_WORK.md) describe the intended falsifiers and prior art.

* Exposure to all labelled turns, discovery of all event keys, deciding what each key contributes and computing the answer are separately testable. In a shared decision table Gemma recovered every event key on 128/128 chats but got 28 totals right, versus 45 direct. Luna missed 22 plans without missing a single positive contribution.
* Granularity mattered on controlled histories. One date at a time gave 58/96 against 28/96 direct. This failed on natural sessions, with 18/62 and two failures versus 31/62 for direct answers from the numbered evidence. Supplying multiple units per proposal repaired line counting without improving direct accuracy. Separate operands also failed on conversational elapsed-day questions.
* In [binary role training](pair_training.json), paired consistency failed to beat ordinary supervision and neither improved the [natural transfer](natural_heads.json). The frozen generative recommendations above do not contain any trained binary update. The original answer chooser and all experimental adapters are separate files. See [checkpoint references](checkpoint.json) and [commands](NEXT.md).
