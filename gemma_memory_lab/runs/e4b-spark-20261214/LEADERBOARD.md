# Paired answer leaderboard

Every comparison uses the first row of its table as the control. Failures score zero in the full denominator. Fixes and losses refer only to complete pairs. All scores are independent binary judgements under the same protocol. The linked JSON files include intervals and valid pair counts. Repeats cover the same questions.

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

The following panels test different question subsets. Some share histories or examples. Dashes indicate a benchmark outside that test. A failed slot contributes zero and disqualifies a comparison from selection. The last readout panel uses the same chronological baseline and test questions as the preceding transport test.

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
