# LoCoMo retrieval results for Mnemo Luna 0.3.0

**On 1,533 scorable questions, the new keyword ranking found every annotated turn for 1,130 questions, up from 1,027.** That is 120 gains and 17 losses at the same number of source turns per question. The gain was positive in all ten conversations. Whether the final answers improve remains open.

[Full aggregate counts and input hash](locomo_v03.json) · [Implementation](../mnemo_luna/locomo.py) · [Live protocol](../ASTRA_START_HERE.md)

## What ran on December 15, 2026

The input was the original LoCoMo file with 272 sessions, 5,882 turns and 1,540 questions in categories 1 through 4. Both arms indexed original speaker turns, adjacent exchanges and supplied BLIP image captions. Both used BM25. No API requests, embeddings, generated facts, distillations, reader answers or judge calls were involved. The loader excludes dataset summaries, observations, image queries and evaluation labels from the bank.

A question counts as recovered only if **all** its annotated supporting turn IDs occur in the selected sources. Six annotations required mechanical ID or separator normalization. Four empty annotations, one malformed annotation and two with unavailable turns were excluded from this metric. All 1,540 remain eligible in the live answer protocol.

## Equal source counts across all four settings

Each setting ranked up to 40 items per question. We flattened their source IDs in rank order, removed duplicate IDs and took the same number of unique turns for all four settings per question. This number was the minimum of 40 and the four available counts, before neighbor expansion. Each setting used 56,961 turns in total. This equalizes source counts. Text length can still differ.

| Ranking and retrieval | Complete evidence | Rate | Gains / losses vs control |
|---|---:|---:|---:|
| Original keyword ranking | 1,027 | 66.99% | — |
| Compiler retrieval changes alone | 1,021 | 66.60% | 1 / 7 |
| Revised keyword ranking alone | 1,130 | 73.71% | 120 / 17 |
| Both changes | 1,130 | 73.71% | 120 / 17 |

The compiler made zero additional gains or losses on this binary measure once the revised ranking was enabled. This exercise tests only its raw retrieval behavior. Source correction links, typed results and instruction handling require extracted records and a reader.

| Question category | Scorable | Original | Both | Gains / losses |
|---|---:|---:|---:|---:|
| Multi-hop | 280 | 47 | 84 | 42 / 5 |
| Temporal | 321 | 235 | 259 | 27 / 3 |
| Open domain | 92 | 23 | 24 | 3 / 2 |
| Single-hop | 840 | 722 | 763 | 48 / 7 |
| All | 1,533 | 1,027 | 1,130 | 120 / 17 |

Multi-hop improved by 13.21 percentage points, but 196 of 280 still lacked at least one annotated turn. A human or model might use alternative evidence. Conversely, a reader might miss the answer even with every annotated turn present.

| Conversation split | Eligible / scorable | Original | Both | Gains / losses |
|---|---:|---:|---:|---:|
| Development, 41, 43, 47, 49 | 636 / 635 | 424 | 466 | 49 / 7 |
| Reserved, 26, 30, 42, 44, 48, 50 | 904 / 898 | 603 | 664 | 71 / 10 |

Development informed the keyword changes. Earlier experiments had already examined some of the reserved histories. Treat this as a repeatable diagnostic. It does not establish generalization to unseen conversations.

## Why the earlier counts differ

The first two-way comparison used the largest common depth for only the original and combined settings. At 59,921 turns per side it gave 1,033 → 1,135 with 118 gains and 16 losses. Repeating it reproduced the same output byte for byte. The four-way comparison above used a common depth across all settings. The JSON includes both under `matched` and `common_combined` respectively.

Expanding the full retrieved items by one neighboring turn gave 1,155 → 1,255, with 112,000 versus 169,315 source turns. Extra sources can also add distracting evidence. Use the equal-count comparison above to evaluate ranking.

## Would previous turns help the writer?

We chose up to five earlier turns for every session using the current session as a keyword query, before looking at the evaluation questions. For the 331 questions whose annotated sources span multiple sessions, we examined the choices for the latest annotated session.

| Prior context | Hit any earlier annotated turn | Hit every earlier annotated turn |
|---|---:|---:|
| Last five turns | 7 / 331 | 4 / 331 |
| Up to five retrieved turns | 52 / 331 | 25 / 331 |

This measures overlap with QA sources. It cannot tell us whether the writer needed those turns. Most earlier references remained outside the selection. The live comparison between `no_history` and `complete` isolates the effect of including retrieved earlier dialogue in the writer.

## Reproduce locally

Run from the package directory. The output contains only aggregate measurements. With the same file, Python 3.12 and the same implementation, compare against the included JSON.

```bash
python -m mnemo_luna.locomo --data "$HOME/code/data/locomo/locomo10.json" \
  --split all --variant factorial --workers 6 --out data/locomo-v03-offline.json
cmp docs/locomo_v03.json data/locomo-v03-offline.json
```
