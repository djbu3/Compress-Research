# Gemma 4 E4B answer leaderboard

First development pass, December 14, 2026. This study uses the public instruction checkpoint verified in [receipt.json](../../spark_e4b/receipt.json). Gemma answered every question. NVIDIA Qwen3.8 27B NVFP4 judged answers independently under the same strict binary prompt. This is a local panel study. The results are neither official full-dataset scores nor comparisons to historical systems.

| Development arm | LoCoMo | Fixes / losses vs raw | LongMemEval-S | Fixes / losses vs raw |
|---|---:|---:|---:|---:|
| Raw top ten | 7/30 | — | 16/30 | — |
| One-hop dialogue links | 14/30 | 8 / 1 | 15/30 | 1 / 2 |
| Same cardinality by rank | 13/30 | 6 / 0 | 16/30 | 2 / 2 |

All 180 generations and grades valid. The linked LoCoMo difference was +23.3 percentage points, with a descriptive 95% conversation bootstrap interval of +10 to +36.7 points across only five histories. LongMemEval has one connected source group, so there is no independent cluster interval. See [aggregate paired scores](dev_first.json) and [research log](RESEARCH_LOG.md).

The [matched repeat](repeated.json) under the repetition guard scored 7/30 raw and 13/30 linked on LoCoMo (+7, −1) and 16/30 raw and 15/30 linked on LongMemEval (+1, −2), with all 120 answers and grades valid.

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
