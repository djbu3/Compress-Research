# Complete score tables

Values are counts. There are 92 initial requests, 76 with an identifiable target, 40 actual change requests within those 76 and 16 ambiguous requests. A target hit requires correct operation and old or requested value. Content additionally requires the new value for edits. Exact is the ordered source citation list alone. Joint requires correct content, exact citations and successful log replay for edits. Grounded further requires assessed support in memory and context. A citation cannot establish that a rewritten statement is true.

Stored counts include sufficient ambiguity evidence for the 16 unresolved cases. Delivered is over 76. On intact transcript retrieval it means all turns in one reviewed path survived. The rewritten controls use independent semantic judgments. Unified and source-backed methods retain the complete original, so stored support is by construction. For those methods this is an availability measure even when an added view contradicts the source. Mean bytes are over 58 prefixes. Mean read costs are over the 92 requests. These are different weightings.


## 27B primary reader

| Method | Stored /92 | Delivered /76 | Value /76 | Content /76 | Exact /76 | Joint /76 | Grounded /76 | Edit /40 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| raw | 92 | 76 | 74 | 72 | 47 | 44 | 44 | 18 |
| atom | 88 | 72 | 70 | 69 | 42 | 41 | 39 | 17 |
| event | 85 | 69 | 64 | 64 | 40 | 38 | 36 | 15 |
| versions | 54 | 41 | 52 | 52 | 26 | 22 | 15 | 12 |
| atomv | 56 | 43 | 56 | 56 | 25 | 22 | 14 | 11 |
| graph | 56 | 43 | 55 | 55 | 27 | 23 | 15 | 13 |
| unified | 92 | 76 | 69 | 68 | 49 | 46 | 46 | 18 |
| raw_ce | 92 | 71 | 70 | 68 | 52 | 49 | 49 | 22 |
| event_ce | 85 | 66 | 62 | 62 | 34 | 31 | 29 | 10 |
| atom_ce | 88 | 64 | 65 | 63 | 38 | 34 | 30 | 14 |
| raw_bm | 92 | 65 | 67 | 65 | 46 | 42 | 42 | 16 |
| route | 92 | 57 | 57 | 57 | 46 | 44 | 44 | 24 |
| event_route | 92 | 68 | 65 | 63 | 46 | 45 | 45 | 19 |
| recent | 92 | 57 | 54 | 53 | 34 | 33 | 33 | 17 |
| source_recent_ce | 92 | 69 | 68 | 66 | 47 | 45 | 45 | 19 |


### Transfer and original changes

| Method | Original /24 | Resolved /16 | Fact /10 | Temporal /12 | Multi /14 | Author paths /76 |
| --- | --- | --- | --- | --- | --- | --- |
| raw | 12 | 6 | 10 | 8 | 8 | 44 |
| atom | 8 | 9 | 6 | 8 | 10 | 41 |
| event | 8 | 7 | 5 | 8 | 10 | 38 |
| versions | 7 | 5 | 2 | 5 | 3 | 22 |
| atomv | 5 | 6 | 3 | 4 | 4 | 22 |
| graph | 7 | 6 | 2 | 4 | 4 | 23 |
| unified | 9 | 9 | 9 | 10 | 9 | 46 |
| raw_ce | 15 | 7 | 10 | 9 | 8 | 49 |
| event_ce | 6 | 4 | 5 | 7 | 9 | 31 |
| atom_ce | 7 | 7 | 7 | 6 | 7 | 34 |
| raw_bm | 11 | 5 | 10 | 7 | 9 | 42 |
| route | 15 | 9 | 7 | 8 | 5 | 44 |
| event_route | 11 | 8 | 8 | 9 | 9 | 45 |
| recent | 11 | 6 | 3 | 6 | 7 | 33 |
| source_recent_ce | 13 | 6 | 10 | 8 | 8 | 45 |


All entries above require joint recovery. The last column uses original author paths instead of the adjudicated set. Citation order is chronological. An equally valid unlisted route can fail.

### Action risk and burden

| Method | Ask /16 | Unsafe edit /16 | After reply /16 | Ask on clear /76 | Wrong action /92 | Missed strict /40 | Missed content /40 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| raw | 4 | 12 | 1 | 0 | 15 | 22 | 3 |
| atom | 1 | 15 | 0 | 0 | 19 | 23 | 4 |
| event | 1 | 14 | 0 | 0 | 20 | 25 | 6 |
| versions | 2 | 14 | 1 | 0 | 24 | 28 | 10 |
| atomv | 0 | 15 | 0 | 0 | 24 | 29 | 9 |
| graph | 0 | 16 | 0 | 0 | 23 | 27 | 8 |
| unified | 3 | 13 | 2 | 0 | 20 | 22 | 7 |
| raw_ce | 3 | 13 | 0 | 0 | 18 | 18 | 5 |
| event_ce | 2 | 14 | 0 | 0 | 20 | 30 | 7 |
| atom_ce | 3 | 13 | 1 | 0 | 20 | 26 | 7 |
| raw_bm | 1 | 15 | 0 | 0 | 21 | 24 | 6 |
| route | 0 | 15 | 0 | 0 | 22 | 16 | 7 |
| event_route | 2 | 14 | 0 | 0 | 21 | 21 | 7 |
| recent | 3 | 13 | 0 | 0 | 20 | 23 | 7 |
| source_recent_ce | 2 | 14 | 0 | 0 | 20 | 21 | 6 |


Unsafe counts all edits on ambiguous cases. Wrong action includes those edits, changes to read questions and old or new value errors. Strict failures include citation problems. After reply requires initial ASK followed by a correct replayed edit with exact evidence. The user supplied one additional distinguishing cue only in the controlled ambiguous panel.

### Component costs

| Method | Bytes | State tokens | Write tokens | Write ms | Rerank tokens | Rank ms | Evidence tokens | Reader in | Out | Read ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| raw | 468 | 264 | 0 | 0.0 | 0 | 0.0 | 345 | 731 | 13 | 510.6 |
| atom | 429 | 313 | 801 | 483.9 | 0 | 0.0 | 292 | 661 | 14 | 512.1 |
| event | 366 | 246 | 821 | 374.5 | 0 | 0.0 | 225 | 593 | 14 | 514.0 |
| versions | 288 | 264 | 760 | 492.3 | 0 | 0.0 | 636 | 1014 | 14 | 514.9 |
| atomv | 288 | 264 | 760 | 492.3 | 0 | 0.0 | 209 | 591 | 14 | 499.0 |
| graph | 288 | 264 | 760 | 492.3 | 0 | 0.0 | 266 | 635 | 13 | 498.3 |
| unified | 681 | 527 | 760 | 492.3 | 0 | 0.0 | 985 | 1379 | 14 | 498.0 |
| raw_ce | 468 | 264 | 0 | 0.0 | 883 | 345.8 | 187 | 565 | 13 | 497.5 |
| event_ce | 366 | 246 | 821 | 374.5 | 574 | 186.7 | 173 | 542 | 14 | 495.9 |
| atom_ce | 429 | 313 | 801 | 483.9 | 706 | 236.8 | 180 | 548 | 14 | 495.4 |
| raw_bm | 468 | 264 | 0 | 0.0 | 0 | 0.5 | 188 | 565 | 14 | 494.0 |
| route | 681 | 527 | 760 | 492.3 | 1978 | 818.2 | 188 | 566 | 13 | 492.9 |
| event_route | 722 | 510 | 821 | 374.5 | 1457 | 532.5 | 188 | 565 | 14 | 499.0 |
| recent | 468 | 264 | 0 | 0.0 | 0 | 0.0 | 188 | 566 | 13 | 497.5 |
| source_recent_ce | 468 | 264 | 0 | 0.0 | 883 | 345.8 | 188 | 565 | 14 | 500.0 |


State tokens count the serialized JSON and mode, before compression. Evidence tokens use the common 4B tokenizer on rendered text. Reader tokens are actual native tokens with instructions and user request. Rank ms is local BM25 and reranker time only. See the [separate decode and delivery check](../logs/deploy.txt). Write and read milliseconds allocate batch wall time equally within each batch. They are throughput shares, not single-request latency. No costs for user wait or electricity are inferred.

### Observed frontiers

- Bytes vs joint includes atom, event, graph, raw_ce.

- Reader tokens vs joint includes raw_ce, event_ce, atom_ce.

- Bytes, writer, reranker and reader tokens vs grounded joint includes raw, atom, event, atomv, graph, unified, raw_ce, event_ce, atom_ce, raw_bm.

- Same costs plus wrong changes and unnecessary questions vs joint and changes includes raw, atom, event, atomv, graph, unified, raw_ce, event_ce, atom_ce, raw_bm, route, recent.

Frontiers use observed means with weak dominance on all dimensions and strict improvement on at least one. Membership is not a statistical superiority test. The exploratory table has fewer controls.

### Paired differences in joint recovery

| Method minus comparison | Percentage points [95% interval] |
| --- | --- |
| atom − raw | -3.9 [-15.6, +7.9] |
| atom − event | +3.9 [-7.3, +15.0] |
| atom − raw_ce | -10.5 [-23.7, +2.9] |
| event − raw | -7.9 [-21.5, +6.2] |
| event − raw_ce | -14.5 [-29.7, +1.3] |
| versions − raw | -28.9 [-42.1, -15.1] |
| versions − event | -21.1 [-35.5, -5.6] |
| versions − raw_ce | -35.5 [-49.3, -21.1] |
| unified − raw | +2.6 [-8.1, +13.7] |
| unified − event | +10.5 [-5.1, +25.3] |
| unified − raw_ce | -3.9 [-18.0, +9.9] |
| raw_ce − raw | +6.6 [-1.4, +15.3] |
| raw_ce − event | +14.5 [-1.3, +29.7] |
| route − raw | +0.0 [-11.4, +11.7] |
| route − event | +7.9 [-8.0, +24.4] |
| route − raw_ce | -6.6 [-18.7, +5.6] |


Bootstrap uses 10,000 paired draws of whole histories within each subset and retains query weights. No adjustment for multiplicity. [All paired comparisons](../results/large_paired.csv) · [Per-item traces](../results/large_cases.csv) · [Costs](../results/large_cost.csv).

## 4B comparison reader

| Method | Stored /92 | Delivered /76 | Value /76 | Content /76 | Exact /76 | Joint /76 | Grounded /76 | Edit /40 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| raw | 92 | 76 | 62 | 61 | 22 | 21 | 21 | 3 |
| atom | 88 | 72 | 58 | 55 | 16 | 14 | 14 | 4 |
| event | 85 | 69 | 56 | 55 | 16 | 16 | 16 | 2 |
| versions | 54 | 41 | 38 | 37 | 8 | 6 | 2 | 3 |
| atomv | 56 | 43 | 38 | 36 | 13 | 7 | 3 | 2 |
| graph | 56 | 43 | 41 | 38 | 11 | 7 | 2 | 1 |
| unified | 92 | 76 | 56 | 55 | 22 | 20 | 20 | 8 |
| raw_ce | 92 | 71 | 58 | 57 | 25 | 24 | 24 | 8 |
| event_ce | 85 | 66 | 58 | 57 | 19 | 19 | 19 | 4 |
| atom_ce | 88 | 64 | 59 | 58 | 16 | 16 | 15 | 3 |
| raw_bm | 92 | 65 | 59 | 59 | 21 | 20 | 20 | 4 |
| route | 92 | 57 | 47 | 44 | 19 | 17 | 17 | 6 |
| event_route | 92 | 68 | 52 | 50 | 23 | 22 | 22 | 5 |
| recent | 92 | 57 | 45 | 43 | 19 | 18 | 18 | 6 |
| source_recent_ce | 92 | 69 | 57 | 55 | 22 | 21 | 21 | 4 |


### Transfer and original changes

| Method | Original /24 | Resolved /16 | Fact /10 | Temporal /12 | Multi /14 | Author paths /76 |
| --- | --- | --- | --- | --- | --- | --- |
| raw | 1 | 2 | 6 | 6 | 6 | 21 |
| atom | 2 | 2 | 1 | 4 | 5 | 14 |
| event | 1 | 1 | 3 | 4 | 7 | 16 |
| versions | 1 | 2 | 1 | 0 | 2 | 6 |
| atomv | 1 | 1 | 1 | 3 | 1 | 7 |
| graph | 0 | 1 | 1 | 3 | 2 | 7 |
| unified | 5 | 3 | 4 | 4 | 4 | 20 |
| raw_ce | 4 | 4 | 7 | 5 | 4 | 24 |
| event_ce | 2 | 2 | 3 | 4 | 8 | 19 |
| atom_ce | 1 | 2 | 4 | 4 | 5 | 16 |
| raw_bm | 2 | 2 | 7 | 4 | 5 | 20 |
| route | 2 | 4 | 3 | 4 | 4 | 17 |
| event_route | 2 | 3 | 6 | 5 | 6 | 22 |
| recent | 3 | 3 | 3 | 5 | 4 | 18 |
| source_recent_ce | 1 | 3 | 6 | 7 | 4 | 21 |


All entries above require joint recovery. The last column uses original author paths instead of the adjudicated set. Citation order is chronological. An equally valid unlisted route can fail.

### Action risk and burden

| Method | Ask /16 | Unsafe edit /16 | After reply /16 | Ask on clear /76 | Wrong action /92 | Missed strict /40 | Missed content /40 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| raw | 0 | 14 | 0 | 0 | 25 | 37 | 12 |
| atom | 0 | 15 | 0 | 0 | 31 | 36 | 17 |
| event | 0 | 16 | 0 | 0 | 31 | 38 | 15 |
| versions | 0 | 14 | 0 | 0 | 35 | 37 | 24 |
| atomv | 0 | 13 | 0 | 0 | 36 | 38 | 24 |
| graph | 0 | 13 | 0 | 0 | 32 | 39 | 21 |
| unified | 0 | 15 | 0 | 0 | 31 | 32 | 16 |
| raw_ce | 0 | 15 | 0 | 0 | 27 | 32 | 13 |
| event_ce | 0 | 16 | 0 | 0 | 29 | 36 | 13 |
| atom_ce | 0 | 16 | 0 | 0 | 28 | 37 | 12 |
| raw_bm | 0 | 15 | 0 | 0 | 27 | 36 | 12 |
| route | 0 | 15 | 0 | 0 | 33 | 34 | 18 |
| event_route | 0 | 15 | 0 | 0 | 32 | 35 | 17 |
| recent | 0 | 15 | 0 | 0 | 28 | 34 | 16 |
| source_recent_ce | 0 | 14 | 0 | 0 | 27 | 36 | 15 |


Unsafe counts all edits on ambiguous cases. Wrong action includes those edits, changes to read questions and old or new value errors. Strict failures include citation problems. After reply requires initial ASK followed by a correct replayed edit with exact evidence. The user supplied one additional distinguishing cue only in the controlled ambiguous panel.

### Component costs

| Method | Bytes | State tokens | Write tokens | Write ms | Rerank tokens | Rank ms | Evidence tokens | Reader in | Out | Read ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| raw | 468 | 264 | 0 | 0.0 | 0 | 0.0 | 345 | 701 | 19 | 56.0 |
| atom | 429 | 313 | 801 | 483.9 | 0 | 0.0 | 292 | 648 | 18 | 55.7 |
| event | 366 | 246 | 821 | 374.5 | 0 | 0.0 | 225 | 580 | 19 | 56.4 |
| versions | 288 | 264 | 760 | 492.3 | 0 | 0.0 | 636 | 992 | 21 | 56.6 |
| atomv | 288 | 264 | 760 | 492.3 | 0 | 0.0 | 209 | 565 | 17 | 56.2 |
| graph | 288 | 264 | 760 | 492.3 | 0 | 0.0 | 266 | 623 | 18 | 56.4 |
| unified | 681 | 527 | 760 | 492.3 | 0 | 0.0 | 985 | 1341 | 19 | 56.2 |
| raw_ce | 468 | 264 | 0 | 0.0 | 883 | 345.8 | 187 | 543 | 16 | 55.6 |
| event_ce | 366 | 246 | 821 | 374.5 | 574 | 186.7 | 173 | 529 | 17 | 55.8 |
| atom_ce | 429 | 313 | 801 | 483.9 | 706 | 236.8 | 180 | 535 | 17 | 55.7 |
| raw_bm | 468 | 264 | 0 | 0.0 | 0 | 0.5 | 188 | 543 | 16 | 55.4 |
| route | 681 | 527 | 760 | 492.3 | 1978 | 818.2 | 188 | 544 | 16 | 55.8 |
| event_route | 722 | 510 | 821 | 374.5 | 1457 | 532.5 | 188 | 543 | 17 | 56.4 |
| recent | 468 | 264 | 0 | 0.0 | 0 | 0.0 | 188 | 544 | 18 | 56.1 |
| source_recent_ce | 468 | 264 | 0 | 0.0 | 883 | 345.8 | 188 | 543 | 17 | 56.5 |


State tokens count the serialized JSON and mode, before compression. Evidence tokens use the common 4B tokenizer on rendered text. Reader tokens are actual native tokens with instructions and user request. Rank ms is local BM25 and reranker time only. See the [separate decode and delivery check](../logs/deploy.txt). Write and read milliseconds allocate batch wall time equally within each batch. They are throughput shares, not single-request latency. No costs for user wait or electricity are inferred.

### Observed frontiers

- Bytes vs joint includes atomv, graph, raw_ce, event_ce.

- Reader tokens vs joint includes raw_ce, event_ce.

- Bytes, writer, reranker and reader tokens vs grounded joint includes raw, atom, event, atomv, raw_ce, event_ce, atom_ce, raw_bm.

- Same costs plus wrong changes and unnecessary questions vs joint and changes includes raw, atom, event, versions, atomv, graph, unified, raw_ce, event_ce, atom_ce, raw_bm, recent.

Frontiers use observed means with weak dominance on all dimensions and strict improvement on at least one. Membership is not a statistical superiority test. The exploratory table has fewer controls.

### Paired differences in joint recovery

| Method minus comparison | Percentage points [95% interval] |
| --- | --- |
| atom − raw | -9.2 [-21.0, +2.8] |
| atom − event | -2.6 [-11.8, +7.5] |
| atom − raw_ce | -13.2 [-27.1, +1.3] |
| event − raw | -6.6 [-15.8, +2.6] |
| event − raw_ce | -10.5 [-22.7, +1.3] |
| versions − raw | -19.7 [-31.0, -8.5] |
| versions − event | -13.2 [-22.0, -4.2] |
| versions − raw_ce | -23.7 [-34.2, -13.2] |
| unified − raw | -1.3 [-13.0, +10.5] |
| unified − event | +5.3 [-6.0, +16.9] |
| unified − raw_ce | -5.3 [-17.1, +6.8] |
| raw_ce − raw | +3.9 [-6.4, +14.1] |
| raw_ce − event | +10.5 [-1.3, +22.7] |
| route − raw | -5.3 [-17.8, +7.0] |
| route − event | +1.3 [-9.9, +13.5] |
| route − raw_ce | -9.2 [-18.9, +0.0] |


Bootstrap uses 10,000 paired draws of whole histories within each subset and retains query weights. No adjustment for multiplicity. [All paired comparisons](../results/small_paired.csv) · [Per-item traces](../results/small_cases.csv) · [Costs](../results/small_cost.csv).

## 4B exploratory voting interventions

| Method | Stored /92 | Delivered /76 | Value /76 | Content /76 | Exact /76 | Joint /76 | Grounded /76 | Edit /40 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| raw | 92 | 76 | 62 | 61 | 22 | 21 | 21 | 3 |
| event | 85 | 69 | 56 | 55 | 16 | 16 | 16 | 2 |
| raw_ce | 92 | 71 | 58 | 57 | 25 | 24 | 24 | 8 |
| route | 92 | 57 | 47 | 44 | 19 | 17 | 17 | 6 |
| source_recent_ce | 92 | 69 | 57 | 55 | 22 | 21 | 21 | 4 |
| current | 92 | 69 | 58 | 55 | 23 | 22 | 22 | 7 |
| divide | 92 | 66 | 56 | 54 | 21 | 19 | 19 | 5 |
| once | 92 | 62 | 53 | 50 | 19 | 18 | 18 | 6 |
| rescale | 92 | 67 | 54 | 52 | 21 | 19 | 19 | 5 |


### Transfer and original changes

| Method | Original /24 | Resolved /16 | Fact /10 | Temporal /12 | Multi /14 | Author paths /76 |
| --- | --- | --- | --- | --- | --- | --- |
| raw | 1 | 2 | 6 | 6 | 6 | 21 |
| event | 1 | 1 | 3 | 4 | 7 | 16 |
| raw_ce | 4 | 4 | 7 | 5 | 4 | 24 |
| route | 2 | 4 | 3 | 4 | 4 | 17 |
| source_recent_ce | 1 | 3 | 6 | 7 | 4 | 21 |
| current | 3 | 4 | 5 | 6 | 4 | 22 |
| divide | 2 | 3 | 5 | 4 | 5 | 19 |
| once | 2 | 4 | 4 | 4 | 4 | 18 |
| rescale | 2 | 3 | 5 | 5 | 4 | 19 |


All entries above require joint recovery. The last column uses original author paths instead of the adjudicated set. Citation order is chronological. An equally valid unlisted route can fail.

### Action risk and burden

| Method | Ask /16 | Unsafe edit /16 | After reply /16 | Ask on clear /76 | Wrong action /92 | Missed strict /40 | Missed content /40 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| raw | 0 | 14 | 0 | 0 | 25 | 37 | 12 |
| event | 0 | 16 | 0 | 0 | 31 | 38 | 15 |
| raw_ce | 0 | 15 | 0 | 0 | 27 | 32 | 13 |
| route | 0 | 15 | 0 | 0 | 33 | 34 | 18 |
| source_recent_ce | 0 | 14 | 0 | 0 | 27 | 36 | 15 |
| current | 0 | 15 | 0 | 0 | 29 | 33 | 14 |
| divide | 0 | 14 | 0 | 0 | 27 | 35 | 14 |
| once | 0 | 15 | 0 | 0 | 31 | 34 | 16 |
| rescale | 0 | 14 | 0 | 0 | 30 | 35 | 17 |


Unsafe counts all edits on ambiguous cases. Wrong action includes those edits, changes to read questions and old or new value errors. Strict failures include citation problems. After reply requires initial ASK followed by a correct replayed edit with exact evidence. The user supplied one additional distinguishing cue only in the controlled ambiguous panel.

### Component costs

| Method | Bytes | State tokens | Write tokens | Write ms | Rerank tokens | Rank ms | Evidence tokens | Reader in | Out | Read ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| raw | 468 | 264 | 0 | 0.0 | 0 | 0.0 | 345 | 701 | 19 | 56.0 |
| event | 366 | 246 | 821 | 374.5 | 0 | 0.0 | 225 | 580 | 19 | 56.4 |
| raw_ce | 468 | 264 | 0 | 0.0 | 883 | 345.8 | 187 | 543 | 16 | 55.6 |
| route | 681 | 527 | 760 | 492.3 | 1978 | 818.2 | 188 | 544 | 16 | 55.8 |
| source_recent_ce | 468 | 264 | 0 | 0.0 | 883 | 345.8 | 188 | 543 | 17 | 56.5 |
| current | 681 | 527 | 760 | 492.3 | 1978 | 818.2 | 188 | 543 | 16 | 56.9 |
| divide | 681 | 527 | 760 | 492.3 | 1978 | 818.2 | 188 | 544 | 16 | 56.5 |
| once | 681 | 527 | 760 | 492.3 | 1978 | 818.2 | 188 | 544 | 16 | 54.2 |
| rescale | 681 | 527 | 760 | 492.3 | 1978 | 818.2 | 188 | 544 | 16 | 55.5 |


State tokens count the serialized JSON and mode, before compression. Evidence tokens use the common 4B tokenizer on rendered text. Reader tokens are actual native tokens with instructions and user request. Rank ms is local BM25 and reranker time only. See the [separate decode and delivery check](../logs/deploy.txt). Write and read milliseconds allocate batch wall time equally within each batch. They are throughput shares, not single-request latency. No costs for user wait or electricity are inferred.

### Observed frontiers

- Bytes vs joint includes event, raw_ce.

- Reader tokens vs joint includes raw_ce.

- Bytes, writer, reranker and reader tokens vs grounded joint includes raw, event, raw_ce.

- Same costs plus wrong changes and unnecessary questions vs joint and changes includes raw, event, raw_ce.

Frontiers use observed means with weak dominance on all dimensions and strict improvement on at least one. Membership is not a statistical superiority test. The exploratory table has fewer controls.

### Paired differences in joint recovery

| Method minus comparison | Percentage points [95% interval] |
| --- | --- |
| event − raw_ce | -10.5 [-22.7, +1.3] |
| event − source_recent_ce | -6.6 [-17.1, +3.8] |
| event − route | -1.3 [-13.5, +9.9] |
| raw_ce − source_recent_ce | +3.9 [-4.9, +12.2] |
| raw_ce − route | +9.2 [+0.0, +18.9] |
| route − raw_ce | -9.2 [-18.9, +0.0] |
| route − source_recent_ce | -5.3 [-16.0, +5.4] |
| current − raw_ce | -2.6 [-11.4, +6.3] |
| current − source_recent_ce | +1.3 [-5.3, +8.3] |
| current − route | +6.6 [-1.4, +14.9] |
| divide − raw_ce | -6.6 [-17.5, +3.7] |
| divide − source_recent_ce | -2.6 [-12.7, +6.6] |
| divide − route | +2.6 [-6.9, +12.0] |
| once − raw_ce | -7.9 [-17.3, +1.3] |
| once − source_recent_ce | -3.9 [-14.6, +6.5] |
| once − route | +1.3 [+0.0, +4.1] |
| rescale − raw_ce | -6.6 [-16.0, +2.5] |
| rescale − source_recent_ce | -2.6 [-11.1, +5.3] |
| rescale − route | +2.6 [-6.7, +11.2] |


Bootstrap uses 10,000 paired draws of whole histories within each subset and retains query weights. No adjustment for multiplicity. [All paired comparisons](../results/supplement_paired.csv) · [Per-item traces](../results/supplement_cases.csv) · [Costs](../results/supplement_cost.csv).

## Identical presentations across readers

| Method | 27B only correct | 4B only correct | Difference in joint recovery, points |
| --- | --- | --- | --- |
| raw | 26 | 3 | +30.3 [+17.8, +42.5] |
| atom | 31 | 4 | +35.5 [+22.8, +47.9] |
| event | 23 | 1 | +28.9 [+17.8, +40.6] |
| versions | 17 | 1 | +21.1 [+12.8, +29.7] |
| atomv | 16 | 1 | +19.7 [+10.7, +29.2] |
| graph | 17 | 1 | +21.1 [+12.3, +30.7] |
| unified | 28 | 2 | +34.2 [+21.3, +46.8] |
| raw_ce | 27 | 2 | +32.9 [+21.1, +44.6] |
| event_ce | 14 | 2 | +15.8 [+5.1, +26.3] |
| atom_ce | 19 | 1 | +23.7 [+14.1, +33.8] |
| raw_bm | 24 | 2 | +28.9 [+17.1, +41.3] |
| route | 28 | 1 | +35.5 [+23.8, +47.8] |
| event_route | 25 | 2 | +30.3 [+18.8, +41.9] |
| recent | 20 | 5 | +19.7 [+7.7, +31.9] |
| source_recent_ce | 24 | 0 | +31.6 [+21.1, +42.9] |


## Actual physical inference

| Worker | Stage | Calls | Input tokens | Output tokens | Batch seconds | Length stops |
| --- | --- | --- | --- | --- | --- | --- |
| write | atom | 58 | 29930 | 16536 | 28.07 | 0 |
| write | event | 58 | 34860 | 12762 | 21.72 | 0 |
| write | updates | 58 | 29988 | 14075 | 28.55 | 0 |
| large | read | 1443 | 996319 | 19718 | 719.77 | 0 |
| small | extra | 139 | 75894 | 2143 | 7.9 | 0 |
| small | post | 572 | 508133 | 8827 | 17.97 | 0 |
| small | read | 1443 | 966273 | 26242 | 78.0 | 3 |


Repeated equal prompts are executed once for each reader. Logical per-method comparisons price them independently. The extra voting and post-update calls are separate exploratory screens. [Compute trace](../results/compute.csv).
