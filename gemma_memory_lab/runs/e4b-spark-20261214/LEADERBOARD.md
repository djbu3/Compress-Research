# Paired answer leaderboard

Every comparison uses the first row of its table as the control. Failures score zero in the full denominator. Fixes and losses refer only to complete pairs. LoCoMo and LongMemEval use the same independent binary judgement protocol. The external BEAM panel uses the separate frozen rubric protocol. The linked JSON files include intervals and valid pair counts. Repeats cover the same questions.

## All E4B · development

| Arm | LoCoMo | Fix / loss | Failed | LongMemEval-S | Fix / loss | Failed |
|---|---:|---:|---:|---:|---:|---:|
| Raw | 7/30 | +0 / −0 | 0 | 16/30 | +0 / −0 | 0 |
| Linked | 14/30 | +8 / −1 | 0 | 15/30 | +1 / −2 | 0 |
| Same number by rank | 13/30 | +6 / −0 | 0 | 16/30 | +2 / −2 | 0 |
| Same number, session order | 11/30 | +4 / −0 | 0 | 15/30 | +0 / −1 | 1 |
| Timeline and instructions | 16/30 | +11 / −2 | 0 | 20/30 | +5 / −1 | 0 |
| Perspective filter | 17/30 | +11 / −1 | 0 | 23/30 | +7 / −0 | 0 |
| Timeline only | 15/30 | +10 / −2 | 0 | 17/30 | +2 / −1 | 0 |
| Instructions only | 14/30 | +8 / −1 | 0 | 16/30 | +3 / −3 | 0 |
| Wider linked timeline | 21/30 | +15 / −1 | 0 | 20/30 | +5 / −1 | 0 |
| Calendar distances | 16/30 | +11 / −2 | 0 | 21/30 | +6 / −1 | 0 |
| Statement retrieval | 20/30 | +14 / −1 | 0 | 18/30 | +4 / −2 | 0 |
| Question outside archive | 15/30 | +10 / −2 | 0 | 20/30 | +4 / −0 | 0 |
| Statement register | 16/30 | +10 / −1 | 0 | 18/30 | +3 / −1 | 0 |
| Speaker ledger | 15/30 | +10 / −2 | 0 | 18/30 | +2 / −0 | 0 |
| Gemma brief | 16/30 | +10 / −1 | 0 | 17/30 | +5 / −4 | 0 |
| Gemma brief with records | 16/30 | +9 / −0 | 0 | 18/30 | +5 / −3 | 0 |

[Paired aggregates](screen.json)

## All E4B · matched repeat

| Arm | LoCoMo | Fix / loss | Failed | LongMemEval-S | Fix / loss | Failed |
|---|---:|---:|---:|---:|---:|---:|
| Raw | 7/30 | +0 / −0 | 0 | 16/30 | +0 / −0 | 0 |
| Linked | 13/30 | +7 / −1 | 0 | 15/30 | +1 / −2 | 0 |
| Perspective filter | 17/30 | +11 / −1 | 0 | 22/30 | +6 / −0 | 0 |
| Wider linked timeline | 20/30 | +14 / −1 | 0 | 20/30 | +5 / −1 | 0 |

[Paired aggregates](repeat_panel.json)

## All E4B · reserved

| Arm | LoCoMo | Fix / loss | Failed | LongMemEval-S | Fix / loss | Failed |
|---|---:|---:|---:|---:|---:|---:|
| Raw | 20/60 | +0 / −0 | 0 | 22/60 | +0 / −0 | 0 |
| Linked | 28/60 | +9 / −1 | 0 | 20/60 | +2 / −4 | 0 |
| Perspective filter | 28/60 | +11 / −3 | 0 | 28/60 | +7 / −1 | 0 |
| Wider linked timeline | 30/60 | +12 / −2 | 0 | 21/60 | +3 / −4 | 0 |

[Paired aggregates](confirmation.json)

## Fixed Qwen reader · development

| Arm | LoCoMo | Fix / loss | Failed | LongMemEval-S | Fix / loss | Failed |
|---|---:|---:|---:|---:|---:|---:|
| Raw | 9/30 | +0 / −0 | 0 | 16/30 | +0 / −0 | 0 |
| Linked | 13/30 | +6 / −2 | 0 | 18/30 | +4 / −2 | 0 |
| Gemma brief | 16/30 | +9 / −2 | 0 | 16/30 | +5 / −5 | 0 |
| Gemma brief with records | 16/30 | +9 / −2 | 0 | 17/30 | +4 / −3 | 0 |

[Paired aggregates](fixed_dev.json)

## Fixed Qwen reader · reserved

| Arm | LoCoMo | Fix / loss | Failed | LongMemEval-S | Fix / loss | Failed |
|---|---:|---:|---:|---:|---:|---:|
| Raw | 21/60 | +0 / −0 | 0 | 28/60 | +0 / −0 | 0 |
| Linked | 30/60 | +9 / −0 | 0 | 24/60 | +1 / −5 | 0 |
| Gemma brief | 28/60 | +10 / −3 | 0 | 23/60 | +4 / −9 | 0 |
| Gemma brief with records | 29/60 | +10 / −2 | 0 | 29/60 | +5 / −4 | 0 |

[Paired aggregates](fixed_reserved.json)

The following panels test different question subsets. Some share histories or examples. Dashes indicate a benchmark outside that test. A failed slot contributes zero and disqualifies a comparison from selection. Each selection panel uses the same chronological baseline and test questions as the preceding session-order panel. In natural use, recall and apply see the same evidence. Empty arms see only the question and date. The wording rule uses apply on cue questions and recall on controls. Post-answer heads see only the question and one response at a time. The layer and geometry forecasts see the original prompts. CE uses binary cross-entropy and rank uses pairwise training. The short policy picks the shorter proposed answer.

## LoCoMo enumeration

| Arm | LoCoMo | Fix / loss | Failed | LongMemEval-S | Fix / loss | Failed |
|---|---:|---:|---:|---:|---:|---:|
| sets_raw | 7/25 | +0 / −0 | 0 | — | — | — |
| sets_wide | 13/25 | +6 / −0 | 0 | — | — | — |
| sets_diary | 16/25 | +9 / −0 | 0 | — | — | — |

[Paired aggregates](sets_first.json)

## LoCoMo enumeration repeat

| Arm | LoCoMo | Fix / loss | Failed | LongMemEval-S | Fix / loss | Failed |
|---|---:|---:|---:|---:|---:|---:|
| sets_raw | 7/25 | +0 / −0 | 0 | — | — | — |
| sets_wide | 14/25 | +7 / −0 | 0 | — | — | — |
| sets_diary | 15/25 | +8 / −0 | 0 | — | — | — |

[Paired aggregates](sets_repeat.json)

## State and elapsed time · Gemma

| Arm | LoCoMo | Fix / loss | Failed | LongMemEval-S | Fix / loss | Failed |
|---|---:|---:|---:|---:|---:|---:|
| base | 10/15 | +0 / −0 | 0 | 26/54 | +0 / −0 | 0 |
| joint | 10/15 | +0 / −0 | 0 | 24/54 | +2 / −4 | 2 |
| separate | 10/15 | +0 / −0 | 0 | 20/54 | +2 / −7 | 2 |
| agreement | 10/15 | +0 / −0 | 0 | 25/54 | +2 / −3 | 0 |
| automatic | 8/15 | +0 / −2 | 0 | 21/54 | +3 / −7 | 2 |

[Paired aggregates](natural_ops.json)

## Quantities · Gemma

| Arm | LoCoMo | Fix / loss | Failed | LongMemEval-S | Fix / loss | Failed |
|---|---:|---:|---:|---:|---:|---:|
| original | 4/19 | +0 / −0 | 0 | 28/62 | +0 / −0 | 0 |
| number | 3/19 | +0 / −1 | 0 | 31/62 | +7 / −4 | 0 |
| list | 0/19 | +0 / −0 | 10 | 2/62 | +1 / −24 | 4 |

[Paired aggregates](counts_g.json)

## Quantities · fixed Qwen

| Arm | LoCoMo | Fix / loss | Failed | LongMemEval-S | Fix / loss | Failed |
|---|---:|---:|---:|---:|---:|---:|
| original | 3/19 | +0 / −0 | 0 | 30/62 | +0 / −0 | 0 |
| number | 0/19 | +0 / −0 | 16 | 13/62 | +2 / −1 | 36 |
| list | 1/19 | +1 / −2 | 2 | 10/62 | +3 / −21 | 5 |

[Paired aggregates](counts_r.json)

## Generated inventories · Gemma

| Arm | LoCoMo | Fix / loss | Failed | LongMemEval-S | Fix / loss | Failed |
|---|---:|---:|---:|---:|---:|---:|
| original | 4/19 | +0 / −0 | 0 | 28/62 | +0 / −0 | 0 |
| total | 4/19 | +1 / −1 | 0 | 9/62 | +5 / −24 | 0 |
| reviewed | 2/19 | +1 / −3 | 0 | 7/62 | +4 / −25 | 0 |

[Paired aggregates](review.json)

## Contributions per proposal · Gemma

| Arm | LoCoMo | Fix / loss | Failed | LongMemEval-S | Fix / loss | Failed |
|---|---:|---:|---:|---:|---:|---:|
| direct | 4/19 | +0 / −0 | 0 | 28/62 | +0 / −0 | 0 |
| lines | 4/19 | +1 / −1 | 0 | 9/62 | +5 / −24 | 0 |
| units | 4/19 | +1 / −1 | 0 | 28/62 | +11 / −11 | 0 |

[Paired aggregates](natural_units.json)

## New units · Gemma

| Arm | LoCoMo | Fix / loss | Failed | LongMemEval-S | Fix / loss | Failed |
|---|---:|---:|---:|---:|---:|---:|
| direct | 3/8 | +0 / −0 | 0 | 10/14 | +0 / −0 | 0 |
| lines | 2/8 | +1 / −2 | 0 | 1/14 | +0 / −9 | 0 |
| units | 3/8 | +1 / −1 | 0 | 4/14 | +0 / −5 | 1 |

[Paired aggregates](natural_extra.json)

## Numbered turns · strict parser

| Arm | LoCoMo | Fix / loss | Failed | LongMemEval-S | Fix / loss | Failed |
|---|---:|---:|---:|---:|---:|---:|
| direct | — | — | — | 28/62 | +0 / −0 | 0 |
| numbered | — | — | — | 31/62 | +5 / −2 | 0 |
| model | — | — | — | 17/62 | +9 / −18 | 5 |
| all | — | — | — | 6/62 | +4 / −10 | 36 |
| lexical | — | — | — | 8/62 | +5 / −14 | 27 |

[Paired aggregates](natural_witness.json)

## Numbered turns · zero accepted

| Arm | LoCoMo | Fix / loss | Failed | LongMemEval-S | Fix / loss | Failed |
|---|---:|---:|---:|---:|---:|---:|
| direct | — | — | — | 28/62 | +0 / −0 | 0 |
| numbered | — | — | — | 31/62 | +5 / −2 | 0 |
| model | — | — | — | 18/62 | +9 / −19 | 0 |
| all | — | — | — | 18/62 | +9 / −19 | 0 |
| lexical | — | — | — | 18/62 | +9 / −19 | 0 |
| isolated | — | — | — | 17/62 | +8 / −19 | 0 |
| session | — | — | — | 18/62 | +9 / −18 | 2 |
| random | — | — | — | 16/62 | +8 / −19 | 1 |

[Paired aggregates](natural_session.json)

## Binary verification · controls are the original YES and NO logits

| Arm | LoCoMo | Fix / loss | Failed | LongMemEval-S | Fix / loss | Failed |
|---|---:|---:|---:|---:|---:|---:|
| base | 2/19 | +0 / −0 | 0 | 7/62 | +0 / −0 | 0 |
| direct | 4/19 | +3 / −1 | 0 | 28/62 | +25 / −4 | 0 |
| ce | 1/19 | +0 / −1 | 0 | 7/62 | +0 / −0 | 0 |
| paired | 1/19 | +0 / −1 | 0 | 6/62 | +0 / −1 | 0 |

[Paired aggregates](natural_heads.json)

## Non-counting session order · fit · primary

| Arm | LoCoMo | Fix / loss | Failed | LongMemEval-S | Fix / loss | Failed |
|---|---:|---:|---:|---:|---:|---:|
| chrono | 22/40 | +0 / −0 | 0 | 22/40 | +0 / −0 | 0 |
| first | 21/40 | +2 / −3 | 0 | 22/40 | +0 / −0 | 0 |
| last | 22/40 | +3 / −3 | 0 | 21/40 | +1 / −2 | 0 |
| only | 11/40 | +0 / −11 | 0 | 16/40 | +0 / −6 | 0 |
| consensus | 20/40 | +1 / −3 | 0 | 22/40 | +0 / −0 | 0 |
| restrict | 21/40 | +0 / −1 | 0 | 21/40 | +0 / −1 | 0 |

[Paired aggregates](transport_scores.json)

## Non-counting session order · test · primary

| Arm | LoCoMo | Fix / loss | Failed | LongMemEval-S | Fix / loss | Failed |
|---|---:|---:|---:|---:|---:|---:|
| chrono | 37/80 | +0 / −0 | 0 | 36/80 | +0 / −0 | 0 |
| first | 38/80 | +3 / −2 | 0 | 35/80 | +1 / −2 | 0 |
| last | 38/80 | +4 / −3 | 1 | 37/80 | +3 / −2 | 0 |
| only | 22/80 | +2 / −17 | 0 | 33/80 | +5 / −8 | 0 |
| consensus | 39/80 | +3 / −1 | 0 | 35/80 | +0 / −1 | 0 |
| restrict | 37/80 | +0 / −0 | 0 | 35/80 | +1 / −2 | 0 |

[Paired aggregates](transport_scores.json)

## Selecting among the same four answers · test · primary

| Arm | LoCoMo | Fix / loss | Failed | LongMemEval-S | Fix / loss | Failed |
|---|---:|---:|---:|---:|---:|---:|
| chrono | 37/80 | +0 / −0 | 0 | 36/80 | +0 / −0 | 0 |
| base | 25/80 | +4 / −16 | 0 | 33/80 | +2 / −5 | 0 |
| question | 37/80 | +0 / −0 | 0 | 36/80 | +0 / −0 | 0 |
| ce | 36/80 | +1 / −2 | 0 | 41/80 | +6 / −1 | 0 |
| rank | 38/80 | +3 / −2 | 1 | 36/80 | +2 / −2 | 0 |
| short | 32/80 | +1 / −6 | 0 | 37/80 | +6 / −5 | 0 |

[Paired aggregates](readout_scores.json)

## Non-counting session order · test · majority sensitivity

| Arm | LoCoMo | Fix / loss | Failed | LongMemEval-S | Fix / loss | Failed |
|---|---:|---:|---:|---:|---:|---:|
| chrono | 40/80 | +0 / −0 | 0 | 38/80 | +0 / −0 | 0 |
| first | 37/80 | +2 / −5 | 0 | 36/80 | +1 / −3 | 0 |
| last | 37/80 | +2 / −4 | 1 | 38/80 | +2 / −2 | 0 |
| only | 25/80 | +3 / −18 | 0 | 34/80 | +4 / −8 | 0 |
| consensus | 38/80 | +2 / −4 | 0 | 36/80 | +0 / −2 | 0 |
| restrict | 40/80 | +0 / −0 | 0 | 37/80 | +1 / −2 | 0 |

[Paired aggregates](transport_repeat.json)

## Selecting among the same four answers · test · majority sensitivity

| Arm | LoCoMo | Fix / loss | Failed | LongMemEval-S | Fix / loss | Failed |
|---|---:|---:|---:|---:|---:|---:|
| chrono | 40/80 | +0 / −0 | 0 | 38/80 | +0 / −0 | 0 |
| base | 27/80 | +4 / −17 | 0 | 33/80 | +1 / −6 | 0 |
| question | 40/80 | +0 / −0 | 0 | 38/80 | +0 / −0 | 0 |
| ce | 41/80 | +2 / −1 | 0 | 42/80 | +5 / −1 | 0 |
| rank | 41/80 | +3 / −1 | 1 | 37/80 | +1 / −2 | 0 |
| short | 35/80 | +1 / −6 | 0 | 39/80 | +5 / −4 | 0 |

[Paired aggregates](readout_repeat.json)

## Natural use of memory · all · primary

| Arm | LoCoMo | Fix / loss | Failed | LongMemEval-S | Fix / loss | Failed |
|---|---:|---:|---:|---:|---:|---:|
| recall | 35/80 | +0 / −0 | 0 | 37/80 | +0 / −0 | 0 |
| apply | 37/80 | +3 / −1 | 0 | 43/80 | +9 / −3 | 0 |
| empty_recall | 0/80 | +0 / −35 | 0 | 0/80 | +0 / −37 | 0 |
| empty_apply | 0/80 | +0 / −35 | 0 | 1/80 | +0 / −36 | 0 |
| rule | 37/80 | +2 / −0 | 0 | 41/80 | +4 / −0 | 0 |
| short | 34/80 | +0 / −1 | 0 | 37/80 | +1 / −1 | 0 |
| base | 36/80 | +1 / −0 | 0 | 40/80 | +4 / −1 | 0 |
| ce | 36/80 | +2 / −1 | 0 | 37/80 | +1 / −1 | 0 |
| rank | 36/80 | +2 / −1 | 0 | 41/80 | +5 / −1 | 0 |

[Paired aggregates](intent_scores.json)

## Natural use of memory · cue · primary

| Arm | LoCoMo | Fix / loss | Failed | LongMemEval-S | Fix / loss | Failed |
|---|---:|---:|---:|---:|---:|---:|
| recall | 15/40 | +0 / −0 | 0 | 24/40 | +0 / −0 | 0 |
| apply | 17/40 | +2 / −0 | 0 | 28/40 | +4 / −0 | 0 |
| empty_recall | 0/40 | +0 / −15 | 0 | 0/40 | +0 / −24 | 0 |
| empty_apply | 0/40 | +0 / −15 | 0 | 0/40 | +0 / −24 | 0 |
| rule | 17/40 | +2 / −0 | 0 | 28/40 | +4 / −0 | 0 |
| short | 15/40 | +0 / −0 | 0 | 24/40 | +0 / −0 | 0 |
| base | 16/40 | +1 / −0 | 0 | 27/40 | +3 / −0 | 0 |
| ce | 17/40 | +2 / −0 | 0 | 24/40 | +0 / −0 | 0 |
| rank | 16/40 | +1 / −0 | 0 | 27/40 | +3 / −0 | 0 |

[Paired aggregates](intent_scores.json)

## Natural use of memory · control · primary

| Arm | LoCoMo | Fix / loss | Failed | LongMemEval-S | Fix / loss | Failed |
|---|---:|---:|---:|---:|---:|---:|
| recall | 20/40 | +0 / −0 | 0 | 13/40 | +0 / −0 | 0 |
| apply | 20/40 | +1 / −1 | 0 | 15/40 | +5 / −3 | 0 |
| empty_recall | 0/40 | +0 / −20 | 0 | 0/40 | +0 / −13 | 0 |
| empty_apply | 0/40 | +0 / −20 | 0 | 1/40 | +0 / −12 | 0 |
| rule | 20/40 | +0 / −0 | 0 | 13/40 | +0 / −0 | 0 |
| short | 19/40 | +0 / −1 | 0 | 13/40 | +1 / −1 | 0 |
| base | 20/40 | +0 / −0 | 0 | 13/40 | +1 / −1 | 0 |
| ce | 19/40 | +0 / −1 | 0 | 13/40 | +1 / −1 | 0 |
| rank | 20/40 | +1 / −1 | 0 | 14/40 | +2 / −1 | 0 |

[Paired aggregates](intent_scores.json)

## Choosing the instruction from the prompt · primary

| Arm | LoCoMo | Fix / loss | Failed | LongMemEval-S | Fix / loss | Failed |
|---|---:|---:|---:|---:|---:|---:|
| recall | 35/80 | +0 / −0 | 0 | 37/80 | +0 / −0 | 0 |
| apply | 37/80 | +3 / −1 | 0 | 43/80 | +9 / −3 | 0 |
| rule | 37/80 | +2 / −0 | 0 | 41/80 | +4 / −0 | 0 |
| ce | 36/80 | +2 / −1 | 0 | 37/80 | +1 / −1 | 0 |
| confidence | 36/80 | +2 / −1 | 0 | 40/80 | +5 / −2 | 0 |
| margin | 37/80 | +3 / −1 | 0 | 40/80 | +5 / −2 | 0 |
| entropy | 36/80 | +2 / −1 | 0 | 42/80 | +7 / −2 | 0 |
| geometry | 37/80 | +3 / −1 | 0 | 40/80 | +4 / −1 | 0 |
| layer30 | 38/80 | +3 / −0 | 0 | 37/80 | +2 / −2 | 0 |

[Paired aggregates](latent_natural.json). CE uses the generated answers. The last five rows use only the prompts.

## Choosing full or single-session records · primary

| Arm | LoCoMo | Fix / loss | Failed | LongMemEval-S | Fix / loss | Failed |
|---|---:|---:|---:|---:|---:|---:|
| chrono | 37/80 | +0 / −0 | 0 | 36/80 | +0 / −0 | 0 |
| only | 22/80 | +2 / −17 | 0 | 33/80 | +5 / −8 | 0 |
| confidence | 33/80 | +1 / −5 | 0 | 35/80 | +2 / −3 | 0 |
| margin | 34/80 | +1 / −4 | 0 | 34/80 | +2 / −4 | 0 |
| entropy | 36/80 | +0 / −1 | 0 | 35/80 | +2 / −3 | 0 |
| geometry | 36/80 | +2 / −3 | 0 | 35/80 | +4 / −5 | 0 |
| layer30 | 36/80 | +2 / −3 | 0 | 37/80 | +4 / −3 | 0 |

[Paired aggregates](context_scores.json)

## Natural use of memory · all · majority sensitivity

| Arm | LoCoMo | Fix / loss | Failed | LongMemEval-S | Fix / loss | Failed |
|---|---:|---:|---:|---:|---:|---:|
| recall | 36/80 | +0 / −0 | 0 | 37/80 | +0 / −0 | 0 |
| apply | 36/80 | +3 / −3 | 0 | 43/80 | +8 / −2 | 0 |
| empty_recall | 0/80 | +0 / −36 | 0 | 0/80 | +0 / −37 | 0 |
| empty_apply | 0/80 | +0 / −36 | 0 | 1/80 | +0 / −36 | 0 |
| rule | 39/80 | +3 / −0 | 0 | 41/80 | +4 / −0 | 0 |
| short | 34/80 | +0 / −2 | 0 | 37/80 | +1 / −1 | 0 |
| base | 35/80 | +1 / −2 | 0 | 40/80 | +4 / −1 | 0 |
| ce | 35/80 | +2 / −3 | 0 | 37/80 | +1 / −1 | 0 |
| rank | 35/80 | +2 / −3 | 0 | 41/80 | +5 / −1 | 0 |

[Paired aggregates](intent_repeat.json)

## Natural use of memory · cue · majority sensitivity

| Arm | LoCoMo | Fix / loss | Failed | LongMemEval-S | Fix / loss | Failed |
|---|---:|---:|---:|---:|---:|---:|
| recall | 14/40 | +0 / −0 | 0 | 24/40 | +0 / −0 | 0 |
| apply | 17/40 | +3 / −0 | 0 | 28/40 | +4 / −0 | 0 |
| empty_recall | 0/40 | +0 / −14 | 0 | 0/40 | +0 / −24 | 0 |
| empty_apply | 0/40 | +0 / −14 | 0 | 0/40 | +0 / −24 | 0 |
| rule | 17/40 | +3 / −0 | 0 | 28/40 | +4 / −0 | 0 |
| short | 14/40 | +0 / −0 | 0 | 24/40 | +0 / −0 | 0 |
| base | 15/40 | +1 / −0 | 0 | 27/40 | +3 / −0 | 0 |
| ce | 16/40 | +2 / −0 | 0 | 24/40 | +0 / −0 | 0 |
| rank | 16/40 | +2 / −0 | 0 | 27/40 | +3 / −0 | 0 |

[Paired aggregates](intent_repeat.json)

## Natural use of memory · control · majority sensitivity

| Arm | LoCoMo | Fix / loss | Failed | LongMemEval-S | Fix / loss | Failed |
|---|---:|---:|---:|---:|---:|---:|
| recall | 22/40 | +0 / −0 | 0 | 13/40 | +0 / −0 | 0 |
| apply | 19/40 | +0 / −3 | 0 | 15/40 | +4 / −2 | 0 |
| empty_recall | 0/40 | +0 / −22 | 0 | 0/40 | +0 / −13 | 0 |
| empty_apply | 0/40 | +0 / −22 | 0 | 1/40 | +0 / −12 | 0 |
| rule | 22/40 | +0 / −0 | 0 | 13/40 | +0 / −0 | 0 |
| short | 20/40 | +0 / −2 | 0 | 13/40 | +1 / −1 | 0 |
| base | 20/40 | +0 / −2 | 0 | 13/40 | +1 / −1 | 0 |
| ce | 19/40 | +0 / −3 | 0 | 13/40 | +1 / −1 | 0 |
| rank | 19/40 | +0 / −3 | 0 | 14/40 | +2 / −1 | 0 |

[Paired aggregates](intent_repeat.json)

## Choosing the instruction from the prompt · majority sensitivity

| Arm | LoCoMo | Fix / loss | Failed | LongMemEval-S | Fix / loss | Failed |
|---|---:|---:|---:|---:|---:|---:|
| recall | 36/80 | +0 / −0 | 0 | 37/80 | +0 / −0 | 0 |
| apply | 36/80 | +3 / −3 | 0 | 43/80 | +8 / −2 | 0 |
| rule | 39/80 | +3 / −0 | 0 | 41/80 | +4 / −0 | 0 |
| ce | 35/80 | +2 / −3 | 0 | 37/80 | +1 / −1 | 0 |
| confidence | 36/80 | +2 / −2 | 0 | 41/80 | +5 / −1 | 0 |
| margin | 37/80 | +3 / −2 | 0 | 41/80 | +5 / −1 | 0 |
| entropy | 36/80 | +2 / −2 | 0 | 42/80 | +6 / −1 | 0 |
| geometry | 36/80 | +3 / −3 | 0 | 40/80 | +3 / −0 | 0 |
| layer30 | 38/80 | +2 / −0 | 0 | 37/80 | +1 / −1 | 0 |

[Paired aggregates](latent_repeat.json). CE uses the generated answers. The last five rows use only the prompts.

## Choosing full or single-session records · majority sensitivity

| Arm | LoCoMo | Fix / loss | Failed | LongMemEval-S | Fix / loss | Failed |
|---|---:|---:|---:|---:|---:|---:|
| chrono | 40/80 | +0 / −0 | 0 | 38/80 | +0 / −0 | 0 |
| only | 25/80 | +3 / −18 | 0 | 34/80 | +4 / −8 | 0 |
| confidence | 38/80 | +2 / −4 | 0 | 38/80 | +2 / −2 | 0 |
| margin | 39/80 | +2 / −3 | 0 | 37/80 | +2 / −3 | 0 |
| entropy | 40/80 | +1 / −1 | 0 | 38/80 | +2 / −2 | 0 |
| geometry | 40/80 | +2 / −2 | 0 | 36/80 | +3 / −5 | 0 |
| layer30 | 41/80 | +3 / −2 | 0 | 37/80 | +3 / −4 | 0 |

[Paired aggregates](context_scores.json)

## BEAM 100K · eight new histories · separate criterion-based outcome

All criteria must receive full credit. The mean first averages criteria within a question. Invalid items contribute zero to both rates. Each table compares against recall. The alternative input for the no-record forecast is blank, while its answer choices use records. Regrading uses a two-of-three vote per criterion, with split or invalid votes retained in the [paired report](external_scores.json).

### Initial grades

| Policy | Strict | Fix / loss | Pairs | Failed | Mean credit |
|---|---:|---:|---:|---:|---:|
| recall | 40/160 | +0 / −0 | 159 | 1 | 0.323 |
| apply | 44/160 | +11 / −6 | 156 | 4 | 0.384 |
| rule | 39/160 | +2 / −2 | 157 | 3 | 0.330 |
| confidence | 41/160 | +6 / −4 | 157 | 3 | 0.329 |
| margin | 42/160 | +6 / −3 | 157 | 3 | 0.339 |
| entropy | 41/160 | +6 / −4 | 157 | 3 | 0.336 |
| geometry | 43/160 | +10 / −6 | 156 | 4 | 0.368 |
| no_records | 42/160 | +7 / −4 | 156 | 4 | 0.374 |
| layer30 | 43/160 | +8 / −4 | 157 | 3 | 0.365 |

### Majority sensitivity

| Policy | Strict | Fix / loss | Pairs | Failed | Mean credit |
|---|---:|---:|---:|---:|---:|
| recall | 39/160 | +0 / −0 | 156 | 4 | 0.311 |
| apply | 45/160 | +10 / −4 | 152 | 5 | 0.382 |
| rule | 39/160 | +3 / −1 | 153 | 7 | 0.319 |
| confidence | 41/160 | +7 / −4 | 154 | 6 | 0.321 |
| margin | 42/160 | +7 / −3 | 154 | 6 | 0.334 |
| entropy | 41/160 | +7 / −4 | 153 | 7 | 0.322 |
| geometry | 44/160 | +9 / −4 | 152 | 5 | 0.367 |
| no_records | 43/160 | +6 / −3 | 153 | 4 | 0.371 |
| layer30 | 43/160 | +7 / −3 | 152 | 6 | 0.354 |

## Retrospective training on instruction differences

The first row is the recall baseline. Each training set excludes the evaluation benchmark. The constant choice is fixed application on these fits. BEAM uses full criterion credit and the other benchmarks use binary matching. These are existing answers, with no second holdout claim. See the [fits, errors and compared pairs](contrast_heads.json).

### Initial grades

| Test | Policy | Strict | Fix / loss | Pairs | Failed |
|---|---|---:|---:|---:|---:|
| LoCoMo | recall | 35/80 | +0 / −0 | 80 | 0 |
| LoCoMo | constant | 37/80 | +3 / −1 | 80 | 0 |
| LoCoMo | pointwise | 37/80 | +3 / −1 | 80 | 0 |
| LoCoMo | difference | 36/80 | +2 / −1 | 80 | 0 |
| LoCoMo | mean | 37/80 | +3 / −1 | 80 | 0 |
| LoCoMo | blank_difference | 36/80 | +1 / −0 | 80 | 0 |
| LongMemEval-S | recall | 37/80 | +0 / −0 | 80 | 0 |
| LongMemEval-S | constant | 43/80 | +9 / −3 | 80 | 0 |
| LongMemEval-S | pointwise | 39/80 | +3 / −1 | 80 | 0 |
| LongMemEval-S | difference | 40/80 | +4 / −1 | 80 | 0 |
| LongMemEval-S | mean | 40/80 | +3 / −0 | 80 | 0 |
| LongMemEval-S | blank_difference | 40/80 | +3 / −0 | 80 | 0 |
| BEAM 100K | recall | 40/160 | +0 / −0 | 159 | 1 |
| BEAM 100K | constant | 44/160 | +11 / −6 | 156 | 4 |
| BEAM 100K | pointwise | 41/160 | +5 / −3 | 157 | 3 |
| BEAM 100K | difference | 42/160 | +8 / −5 | 156 | 4 |
| BEAM 100K | mean | 41/160 | +7 / −5 | 156 | 4 |
| BEAM 100K | blank_difference | 39/160 | +5 / −5 | 157 | 3 |

### Majority sensitivity

| Test | Policy | Strict | Fix / loss | Pairs | Failed |
|---|---|---:|---:|---:|---:|
| LoCoMo | recall | 36/80 | +0 / −0 | 80 | 0 |
| LoCoMo | constant | 36/80 | +3 / −3 | 80 | 0 |
| LoCoMo | pointwise | 35/80 | +2 / −3 | 80 | 0 |
| LoCoMo | difference | 36/80 | +2 / −2 | 80 | 0 |
| LoCoMo | mean | 36/80 | +3 / −3 | 80 | 0 |
| LoCoMo | blank_difference | 35/80 | +1 / −2 | 80 | 0 |
| LongMemEval-S | recall | 37/80 | +0 / −0 | 80 | 0 |
| LongMemEval-S | constant | 43/80 | +8 / −2 | 80 | 0 |
| LongMemEval-S | pointwise | 39/80 | +3 / −1 | 80 | 0 |
| LongMemEval-S | difference | 39/80 | +3 / −1 | 80 | 0 |
| LongMemEval-S | mean | 40/80 | +3 / −0 | 80 | 0 |
| LongMemEval-S | blank_difference | 40/80 | +3 / −0 | 80 | 0 |
| BEAM 100K | recall | 39/160 | +0 / −0 | 156 | 4 |
| BEAM 100K | constant | 45/160 | +10 / −4 | 152 | 5 |
| BEAM 100K | pointwise | 41/160 | +4 / −1 | 152 | 6 |
| BEAM 100K | difference | 42/160 | +7 / −3 | 152 | 6 |
| BEAM 100K | mean | 41/160 | +6 / −3 | 152 | 6 |
| BEAM 100K | blank_difference | 40/160 | +5 / −4 | 153 | 5 |
