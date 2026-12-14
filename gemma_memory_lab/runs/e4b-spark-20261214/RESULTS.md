# Gemma 4 E4B answer leaderboard

First development pass, December 14, 2026. This study uses the public instruction checkpoint verified in [receipt.json](../../spark_e4b/receipt.json). Gemma answered every question. NVIDIA Qwen3.8 27B NVFP4 judged answers independently under the same strict binary prompt. This is a local panel study. The results are neither official full-dataset scores nor comparisons to historical systems.

| Development arm | LoCoMo | Fixes / losses vs raw | LongMemEval-S | Fixes / losses vs raw |
|---|---:|---:|---:|---:|
| Raw top ten | 7/30 | — | 16/30 | — |
| One-hop dialogue links | 14/30 | 8 / 1 | 15/30 | 1 / 2 |
| Same cardinality by rank | 13/30 | 6 / 0 | 16/30 | 2 / 2 |

All 180 generations and grades valid. The linked LoCoMo difference was +23.3 percentage points, with a descriptive 95% conversation bootstrap interval of +10 to +36.7 points across only five histories. LongMemEval has one connected source group, so there is no independent cluster interval. See [aggregate paired scores](dev_first.json) and [research log](RESEARCH_LOG.md).

The [matched repeat](repeated.json) under the repetition guard scored 7/30 raw and 13/30 linked on LoCoMo (+7, −1) and 16/30 raw and 15/30 linked on LongMemEval (+1, −2), with all 120 answers and grades valid.
