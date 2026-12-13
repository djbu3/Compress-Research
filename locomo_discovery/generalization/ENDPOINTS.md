# What happens when the pair ranking stays fixed?

This exploratory test followed the [LongMemEval-S transfer result](CE.md). The same 488 histories and raw cached Pair32 logits were used. All 459 non-abstention questions counted at evaluation. We varied only the rule for returning chunks. No new inference, semantic review or method selection was performed.

Within a session, an adjacent pair can include two pieces of one long message. The first endpoint is the earlier chunk and the second is the later one. **Both** emits both in chronological order. **First** and **Second** emit only their named endpoints. **HigherBM25** emits the endpoint that ranked higher in the original full-history singleton BM25 index, preferring earlier positions on ties. **OnePerSession** emits both endpoints of the first ranked pair per session, then both endpoints of deferred pairs in original order. Its first pass includes the lexical tail. Every rule retains singleton groups and suppresses duplicate chunks after first emission. The same strict prefixes apply.

## Results at 256 tokens

Each triple gives the percentage with text from **every target session**, the percentage with **all pieces of every marked message**, and the **mean number of distinct sessions returned**, including irrelevant ones. The strata use the number of gold sessions. The last two columns average over all eligible questions.

| Rule | Overall (459) | One target (165) | Multiple targets (294) | Chunks | Qwen tokens |
| --- | ---: | ---: | ---: | ---: | ---: |
| Both | 35.73 / 17.86 / 1.061 | 90.30 / 47.27 / 1.048 | 5.10 / 1.36 / 1.068 | 2.27 | 209.92 |
| First | 54.25 / 28.32 / 1.425 | 92.73 / 47.88 / 1.230 | 32.65 / 17.35 / 1.534 | 2.45 | 206.61 |
| Second | 48.80 / 11.11 / 1.320 | 92.12 / 29.70 / 1.145 | 24.49 / 0.68 / 1.418 | 2.10 | 215.44 |
| HigherBM25 | 56.43 / 29.41 / 1.473 | 93.33 / 49.09 / 1.291 | 35.71 / 18.37 / 1.575 | 2.22 | 204.97 |
| OnePerSession | 40.31 / 18.74 / 1.207 | 91.52 / 46.67 / 1.279 | 11.56 / 3.06 / 1.167 | 2.21 | 207.70 |

Returning both chunks often spent the available space on one session. The largest change appeared when several sessions were required. Holding scores fixed, HigherBM25 gained 95 complete session sets with no losses. It gained 64 complete marked-message sets and lost 11. The respective changes in percentage points were +20.70 [17.21, 24.40] and +11.55 [8.06, 14.81] across 459 queries. Intervals are descriptive paired 95% percentile bootstraps with 2,000 draws, seed 17 and no multiplicity correction.

Coverage and message completeness can move in opposite directions. At 1,000 tokens HigherBM25 reached 86.06% session coverage and 51.85% marked completeness, compared with 76.91% and 62.31% for Both. At 256, First and Second also differed sharply on complete messages. These findings identify a cost of sending both neighbors under a tight prefix. They do not establish a general preference for a particular endpoint, semantic sufficiency or answer quality.

## Reproduction and cost

[Commands](CE_REPLAY.md#exploratory-endpoint-controls) and [implementation](endpoints.py) cover 1, 3, 5, 10 and 20 records plus 128, 256, 512 and 1,000 Qwen tokens. [Per-question outcomes](runs/endpoints/per_query.csv), [summary](runs/endpoints/summary.csv), [paired differences](runs/endpoints/paired.csv) and [prefix traces](runs/endpoints/traces.jsonl) are saved. Each token prefix includes the date, role and final LF, stopping at the first overflow.

The [scanner](logs/ce_missing.out) identified 54 potentially relevant pairs on 45 histories with both endpoints outside the 96 cached singleton ranks. [Local recovery](endpoint_recover.py) rebuilt those histories' lexical ranks from the label-free projection, matching the stored top 96 and all cached chunk texts and positions. Original positions break ties. Cached CE scores reranked the first 32 lexical pairs. Positions 33–96 kept lexical order. [Reproduction checks](logs/ep_apply.out) matched every original Pair32 prefix, location, cost and 256-token digest. [The diversity check](logs/ep_check.out) confirmed at least 22 first-pass records per history, enough through the overflow probe. No requested prefix reached the deferred second pass.

The six commands took 102.58 CPU seconds and 103.28 summed wall seconds, peaking at 153,060 KiB RSS. [Lexical reconstruction](logs/ep_recover.time) and [application and scoring](logs/ep_apply.time) account for nearly all work. Costs exclude the prior experiment's index and neural scoring.

## Follow-up at four token caps

After seeing these results we tested one additional rule, **Half**. At budget B, tokenize the original rendered pair alone, before removing any duplicates. If the full pair costs at most B/2, emit both chunks in order. Otherwise emit only the higher BM25 endpoint. Keep every singleton. Deduplicate after choosing, then stop at the first overflow. This uses the total budget even after some chunks have been emitted.

Triples retain the same meaning as above. The two reference columns give overall session and marked percentages.

| Budget | Half overall (459) | Half one target (165) | Half multiple (294) | Chunks | Qwen tokens | Both | HigherBM25 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 128 | 33.12 / 14.81 / 1.017 | 90.30 / 40.00 / 1.018 | 1.02 / 0.68 / 1.017 | 1.05 | 93.71 | 32.24 / 14.16 | 33.12 / 14.81 |
| 256 | 55.99 / 28.76 / 1.451 | 92.73 / 49.09 / 1.242 | 35.37 / 17.35 / 1.568 | 2.37 | 208.28 | 35.73 / 17.86 | 56.43 / 29.41 |
| 512 | 62.31 / 42.48 / 1.577 | 93.94 / 67.27 / 1.345 | 44.56 / 28.57 / 1.707 | 4.93 | 459.33 | 62.31 / 42.48 | 74.51 / 43.79 |
| 1000 | 76.91 / 62.31 / 2.183 | 95.76 / 78.18 / 2.030 | 66.33 / 53.40 / 2.269 | 9.98 | 947.96 | 76.91 / 62.31 | 86.06 / 51.85 |

The most expensive visited group cost 239 tokens. At 512 and 1,000 tokens Half exactly reproduced Both through the overflow probe on every history. At 256 tokens the rule retained much of the gain from emitting just the stronger lexical match. We used one threshold and the same histories that suggested the rule. Independent validation would be needed to recommend it.

The [implementation](endpoint_half.py) produced [488 traces](runs/endpoints/half_traces.jsonl), [1,836 outcomes](runs/endpoints/half_per_query.csv) and [stratified summaries](runs/endpoints/half_summary.csv). [Tests and checks](logs/ep_half.out) cover the exact threshold, shared endpoints, ties and prefix identity. This [additional run](logs/ep_half.time) took 11.97 CPU seconds and 11.99 wall seconds.
