# What LoCoMo memories keep and retrieve

**Use the uncapped direct patch for short retrieval budgets.** It supplied all required facts for 38.27% of questions at five records and 38.57% at 256 tokens. Its packed index averaged 165,115 bytes per conversation. Joint greedy stored more evidence, but search often missed one or more required records. Raw dialogue preserved the most evidence and led at 1,000 retrieved tokens. Even the strongest short-budget result leaves most questions incomplete.

**Under a strict 1,000-token storage cap, the digest costs the least in bytes and maintenance tokens.** It preserved 9.88% of complete evidence sets. None of the capped memories is reliable for factual recall. Index vectors and offsets are charged separately in bytes. No final QA answers were generated and no memory algorithm was changed.

[Explore every comparison question](EVIDENCE.html) · [Evidence rows](tables/review/facts.csv) · [Reference sets](tables/panels.csv) · [All tables](tables/review/aggregate.csv) · [Reproduce](README.md) · [Run log](commands_run.txt)

## Complete evidence at retrieval

The seven previously exposed comparison histories contain 202 sessions and 1,001 eligible positive questions. Rates are percentages averaged equally across histories. **Full** means the whole stored state has a sufficient, uncontested set of facts. **FactRecallAll@k** requires one such set within the first k ranked passages alone. A partial answer premise earns zero. The primary judgments are explicit passage combinations from independent Codex readers. These are AI-assisted readings, with no human gold adjudication.

| Stored memory | Full | @1 | @3 | @5 | @10 | @20 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Digest · B | 9.88 | 3.53 | 4.91 | 6.42 | 8.10 | 9.88 |
| List · B | 9.03 | 4.69 | 6.46 | 7.45 | 8.53 | 9.03 |
| Joint greedy · B | 3.08 | 1.93 | 2.90 | 2.90 | 2.90 | 2.99 |
| Direct patch · F | 53.51 | 25.29 | 34.32 | 38.27 | 42.70 | 46.18 |
| Joint greedy · F | 63.66 | 15.73 | 23.10 | 27.62 | 33.50 | 39.36 |
| Raw dialogue | 99.54 | 14.25 | 24.36 | 31.00 | 39.12 | 50.62 |

B is the original strict cap. F favors preservation and allows overflow. The capped list and digest rewrite their state. The direct patch edits the existing list. Joint greedy generates atoms and alternatives together, selects by coverage per token and bounds its online verification. The raw baseline appends the same original dialogue available to construction.

### Equal retrieved-token budgets

Each column caps the tokens returned to a caller. Whole records are taken in rank order until the first one cannot fit, even when that leaves room for a shorter later record. This rule can return no records or more than 20. The final two columns show the actual mean number of records at 256 tokens and the actual mean tokens at five records.

| Memory | 64 | 128 | 256 | 512 | 1,000 | Records at 256 | Tokens at @5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Digest | 3.31 | 4.37 | 5.99 | 7.66 | 9.72 | 3.95 | 286 |
| List | 4.98 | 6.81 | 8.01 | 8.92 | 9.03 | 7.01 | 177 |
| JG-B | 2.90 | 2.90 | 2.90 | 3.08 | 3.08 | 13.38 | 93 |
| Patch | 22.05 | 32.99 | 38.57 | 42.99 | 46.57 | 5.56 | 219 |
| JG-F | 19.30 | 25.26 | 31.78 | 37.92 | 43.81 | 9.07 | 138 |
| Raw | 11.77 | 22.65 | 32.42 | 43.26 | 54.22 | 6.32 | 197 |

The patch leads raw at 256 tokens by **6.15 points**. Raw leads at 1,000 by **7.64 points**. Five records give different amounts of text to different methods. The patch advantage over joint greedy narrows from 10.65 points at five records to 6.79 points at 256 tokens. Splitting long prose puts a line feed after each returned passage. This extra cost pushes two digest cases beyond 1,000 payload tokens even though the stored text fits.

### Uncertainty across histories

Each cell is the first method minus the second in percentage points with a descriptive 95% paired interval. I resampled seven whole histories in pairs 2,000 times with seed 17. Small samples, prior exposure, labels and a single construction run limit interpretation. The intervals do not include annotation uncertainty or adjust for multiple comparisons.

| Difference | Full | @5 | @20 | 256 tokens | 1,000 tokens |
| --- | ---: | ---: | ---: | ---: | ---: |
| Patch − JG-F | -10.15 [-15.67, -3.64] | +10.65 [+7.14, +14.47] | +6.83 [+2.83, +11.28] | +6.79 [+3.68, +9.86] | +2.76 [-0.98, +7.04] |
| Patch − Raw | -46.03 [-51.87, -39.91] | +7.27 [+1.08, +13.76] | -4.43 [-10.61, +1.55] | +6.15 [+0.97, +11.48] | -7.64 [-12.44, -2.20] |
| List − Digest | -0.85 [-5.04, +2.39] | +1.03 [-2.03, +3.69] | -0.85 [-5.04, +2.39] | +2.02 [-0.83, +4.48] | -0.68 [-4.82, +2.52] |

The ranking between the two direct capped methods remains uncertain. The list returned more complete evidence in short prefixes. The digest used fewer bytes and acquired more recent information.

## Where evidence is lost

The first three columns partition 1,001 questions per method. A conflict means explicit incompatible evidence blocks complete coverage on at least one route and no route succeeds. Some of these cases also lack other facts. The next columns count only **stored, complete** questions broken by the retrieval cutoff. The final two columns show how many of those misses could have fit under the same budget if the right records had been selected.

| Memory | Complete | Missing | Conflict | Lost @5 | Lost @20 | Fit within 5 | Fit within 256 tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Digest | 96 | 901 | 4 | 34 | 0 | 34 / 34 | 38 / 38 |
| List | 90 | 909 | 2 | 15 | 0 | 15 / 15 | 10 / 10 |
| JG-B | 30 | 971 | 0 | 2 | 1 | 2 / 2 | 2 / 2 |
| Patch | 533 | 461 | 7 | 149 | 71 | 148 / 149 | 145 / 145 |
| JG-F | 638 | 361 | 2 | 358 | 240 | 355 / 358 | 316 / 316 |
| Raw | 997 | 3 | 1 | 687 | 491 | 674 / 687 | 663 / 673 |

The fit check minimizes the union of records over alternative reviewed support combinations. It is an offline feasibility bound. It does not predict how often a new ranker will succeed. For raw dialogue, one stored conflict drops out at @20, yielding a locally complete retrieval despite conflicting full text. This explains why 997 − 491 + 1 yields 507 successes.

**The capped methods lose evidence before retrieval.** At @20 the digest and list expose every complete stored question, and JG-B misses just one. For JG-F, 358 of its 638 complete questions fail at @5. In 355 of those cases a sufficient set already fits within five records. The raw baseline has an even larger ranking problem.

### Fractional recovery

Each atom counts once within a route. I take the highest fraction of supported, uncontested atoms over eligible routes. This secondary metric depends on how claims are divided.

| Memory | Full | @1 | @3 | @5 | @10 | @20 | 256 tokens | 1,000 tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Digest | 13.56 | 4.79 | 6.90 | 9.11 | 11.36 | 13.56 | 8.28 | 13.40 |
| List | 12.56 | 6.68 | 9.16 | 10.33 | 11.82 | 12.49 | 11.13 | 12.56 |
| JG-B | 5.43 | 2.69 | 4.26 | 4.45 | 4.68 | 5.09 | 4.86 | 5.43 |
| Patch | 59.51 | 29.42 | 39.44 | 43.81 | 48.46 | 52.48 | 44.20 | 53.31 |
| JG-F | 68.77 | 18.91 | 28.00 | 33.18 | 39.36 | 45.43 | 37.54 | 49.88 |
| Raw | 99.54 | 16.01 | 27.47 | 34.59 | 43.16 | 55.23 | 35.94 | 59.02 |

### Which questions need more context?

Cells show full preservation / FactRecallAll@5. The denominators count questions across the seven histories. For open-domain questions, the target is the personal premise present in dialogue. A premise may permit several conclusions.

| Memory | Multi-hop · 172 | Temporal · 180 | Open · 71 | Single-hop · 578 |
| --- | ---: | ---: | ---: | ---: |
| Digest | 7.23 / 3.48 | 11.80 / 7.44 | 8.32 / 8.32 | 10.14 / 6.85 |
| List | 8.16 / 6.40 | 5.14 / 4.63 | 18.68 / 12.27 | 9.36 / 7.89 |
| JG-B | 1.72 / 1.12 | 5.48 / 5.48 | 3.96 / 3.96 | 2.44 / 2.30 |
| Patch | 49.89 / 20.99 | 47.27 / 40.14 | 66.98 / 39.92 | 55.21 / 42.86 |
| JG-F | 58.17 / 12.43 | 57.58 / 33.52 | 76.66 / 26.75 | 66.77 / 30.51 |
| Raw | 100.00 / 12.33 | 100.00 / 44.95 | 98.90 / 24.32 | 99.32 / 33.53 |

### Examples to inspect

Question numbers are zero-based within their history. Passage numbers and ranks are one-based. Use the [offline explorer](EVIDENCE.html) to inspect both the returned set and all reviewed alternatives.

- **Stored, missed by ranking.** In conv-42 q118, JG-F places the May cake at rank 3 and the coconut cream detail at rank 22. Even @20 is incomplete. The patch combines the facts in passage 46 at rank 1.
- **Joint support.** In conv-42 q99, patch passages 4 and 5 describe the festival plan and the producer review. One appears at rank 3, the other at 4. The digest lacks a complete route.
- **Partial evidence.** In conv-42 q115, one patch passage about drama is first. The separate preference for emotionally driven films ranks 31st.
- **Time distortion.** In conv-43 q37, the digest turns a relative reference to the previous week into an exact October date. In conv-48 q22, JG-F assigns the February 1 reporting date to an event described as occurring the previous day.
- **Source conflict.** In conv-50 q75, the raw May 1 shop statement is sixth. A May 16 statement dating the opening to the prior week is 30th. A smaller prefix hides the conflict.
- **Wrong recipient.** In conv-50 q163, a capped list says Calvin gave Dave a necklace. D4:24–26 describe Calvin receiving it from another artist. The altered statement ranks first for the foil.

## What persists across updates

The first three columns are **reviewed final preservation** by the session third in which a sufficient evidence route first became available. This is an age breakdown, with different question types in each third. The next two columns come from reading one adjacent pair of mid-history updates per conversation. Each pair samples 18 previously eligible questions plus up to six new ones by hash. Kept is conditional on already holding all facts. Acquired means complete at the first eligible session.

| Memory | Early · 320 | Middle · 311 | Late · 370 | Kept / held | Acquired / new | Unchanged / 202 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Digest | 11.16 | 9.84 | 6.46 | 27 / 29 | 11 / 33 | 31 |
| List | 25.89 | 1.62 | 0.25 | 23 / 23 | 0 / 33 | 156 |
| JG-B | 4.92 | 2.34 | 2.10 | 10 / 10 | 1 / 33 | 34 |
| Patch | 60.66 | 55.02 | 45.71 | 81 / 81 | 22 / 33 | 0 |
| JG-F | 71.18 | 63.12 | 57.04 | 88 / 88 | 28 / 33 | 0 |
| Raw | 98.89 | 99.68 | 100.00 | 125 / 125 | 33 / 33 | 0 |

The capped list retained all 23 previously complete sample items but added none of 33 newly eligible ones. It committed an identical memory on 156 of 202 updates, and 164 proposals exceeded the cap. The digest had 43 oversized proposals. High conditional retention can reward a memory that stops learning. The sample comprises just seven transitions and two observed losses across all six arms. Use it to check acquisition, with little power to estimate rare drops.

### Full chronological series from the independent automatic verifier

The same automatic verifier scores every successive state, including the endpoint of each series. Rates below are equal-history percentages. Held pairs pool transitions where the previous state was complete. At +5 and +10 the denominator is questions complete at first eligibility with enough follow-up. These rates permit intervening drops. Never and lost count questions never scored complete, and questions once scored complete but incomplete at the end.

| Memory | Acquired % | Retained % | Kept / held pairs | +5 % | +10 % | Never | Lost at end | Final % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Digest | 35.31 | 87.71 | 3268 / 3601 | 45.42 | 42.92 | 520 | 214 | 26.99 |
| List | 16.32 | 99.79 | 3641 / 3648 | 97.96 | 97.80 | 814 | 7 | 17.81 |
| JG-B | 15.36 | 93.70 | 1683 / 1794 | 70.05 | 53.79 | 826 | 105 | 7.44 |
| Patch | 71.79 | 99.33 | 9456 / 9517 | 92.52 | 93.27 | 256 | 57 | 69.17 |
| JG-F | 70.35 | 99.98 | 9705 / 9707 | 100.00 | 100.00 | 254 | 1 | 74.20 |
| Raw | 90.86 | 100.00 | 12210 / 12210 | 100.00 | 100.00 | 70 | 0 | 93.08 |

On the reviewed mid-history pairs the model detected 1 of 2 observed losses and marked 5 in total. It agreed on 88 of 95 reviewed acquisitions and marked 103 in total. These automated estimates can be optimistic, particularly for the digest. Endpoint reliability is quantified below. [Question histories](tables/auto/lifetimes.csv) · [Every session and cutoff](tables/auto/session.csv) · [Transition audit](tables/adjacent_agreement.csv)

## What the system has to store

Endpoint means per conversation. Text tokens sum the original lines without newline separators. Serialized tokens count the exact committed string with dates, speakers, delimiters and all embedded metadata. The packed deployment file holds the original UTF-8 once, 768 bytes of FP16 embedding per passage, four bytes per byte offset and a 16-byte header. The shared model and tokenizer are common fixed installation costs. No QA, source sidecar, ledger, free retrieval keys or previous memories are present in that file.

| Memory | Text tokens | Serialized tokens | UTF-8 B | Passages | Key B | Other B | Total B | % of raw |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Digest | 813 | 813 | 3,835 | 15 | 11,410 | 75 | 15,321 | 2.63 |
| List | 998 | 998 | 4,332 | 30 | 22,821 | 135 | 27,287 | 4.69 |
| JG-B | 987 | 987 | 3,627 | 54 | 41,143 | 230 | 45,000 | 7.73 |
| Patch | 6,912 | 6,912 | 31,102 | 174 | 133,303 | 710 | 165,115 | 28.38 |
| JG-F | 14,071 | 14,071 | 54,983 | 469 | 360,082 | 1,891 | 416,956 | 71.66 |
| Raw | 24,381 | 24,382 | 91,579 | 635 | 487,680 | 2,556 | 581,815 | 100.00 |

All 606 comparison commits under the text cap passed exact tokenization. The cap covers serialized language tokens. It does not cap the binary index. JG-B averages fewer text bytes than the digest yet uses nearly three times the total bytes because of its many short passages. Packing the index is a strict cost even when vectors can be recomputed elsewhere.

### Maintenance and query latency

Prior construction on the DGX Spark used Qwen3-4B-Instruct-2507-FP8, 35 concurrent chains and one generation call per comparison update. The table charges every logical request including discarded proposals, shared calls, and online verification. Generation and audit counts cover 202 updates per arm. The median and 95th percentile update times reflect that original load. They exclude this diagnostic. Raw ingestion required no model generation and had no measured writer latency.

| Memory | Gen in / out | Audit calls | Audit in / out | Tokens per update | Writer p50 / p95 s |
| --- | ---: | ---: | ---: | ---: | ---: |
| Digest | 338,321 / 134,563 | 0 | 0 / 0 | 2,341 | 71.47 / 142.75 |
| List | 406,589 / 215,671 | 0 | 0 / 0 | 3,080 | 82.60 / 168.64 |
| JG-B | 449,657 / 89,804 | 221 | 341,570 / 9,281 | 4,407 | 66.08 / 99.93 |
| Patch | 914,256 / 57,073 | 0 | 0 / 0 | 4,809 | 31.26 / 77.07 |
| JG-F | 1,804,053 / 96,098 | 340 | 564,368 / 15,161 | 12,276 | 74.92 / 128.22 |
| Raw | 0 / 0 | 0 | 0 / 0 | 0 | — / — |

I replayed incremental indexing separately, reusing only unchanged passages from the immediately previous index. Query latency includes encoding the original question, exhaustive ranking, budget stops and payload selection from an already loaded index. The CPU was an Intel Core i7-7500U, one thread. Each comparison method served 1,489 questions without a query cache. Load and index refresh are separate from lookup. All times below are milliseconds.

| Memory | Mean refresh | Refresh p95 | Mean load | Query p50 | Query p95 | Rank p50 | Rank p95 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Digest | 96.51 | 205.66 | 2.68 | 12.29 | 16.76 | 0.09 | 0.13 |
| List | 21.64 | 98.92 | 2.48 | 12.29 | 17.27 | 0.09 | 0.14 |
| JG-B | 39.38 | 111.00 | 2.43 | 12.46 | 19.24 | 0.10 | 0.16 |
| Patch | 118.40 | 217.65 | 19.49 | 12.52 | 18.97 | 0.12 | 0.18 |
| JG-F | 297.69 | 588.16 | 33.50 | 12.28 | 16.92 | 0.17 | 0.25 |
| Raw | 499.80 | 775.80 | 59.84 | 12.52 | 17.92 | 0.19 | 0.28 |

Question encoding dominates this local workload. Tiny differences in median latency are sensitive to CPU load. Retrieval needs no per-query semantic verification or LLM call. [Every update and memory size](tables/storage.csv) · [Costs by method](tables/cost.csv) · [Per-history costs](tables/cost_per_conv.csv)

## Which tradeoffs survive comparison?

Methods on a frontier have no observed competitor at least as good on every listed dimension and strictly better on one. Size uses packed bytes. The middle view also maximizes full preservation. The final view additionally minimizes maintenance tokens per update and mean refresh time. See [all frontiers and dominators](tables/review/pareto.csv) for serialized-token and p95 query variants. These are observed means with no allowance for uncertainty.

| Retrieval target | Bytes and recall | Add full preservation | Add maintenance |
| --- | ---: | ---: | ---: |
| full | Digest, Patch, JG-F, Raw | Digest, Patch, JG-F, Raw | Digest, List, Patch, JG-F, Raw |
| k1 | Digest, List, Patch | Digest, List, Patch, JG-F, Raw | Digest, List, Patch, JG-F, Raw |
| k3 | Digest, List, Patch | Digest, List, Patch, JG-F, Raw | Digest, List, Patch, JG-F, Raw |
| k5 | Digest, List, Patch | Digest, List, Patch, JG-F, Raw | Digest, List, Patch, JG-F, Raw |
| k10 | Digest, List, Patch | Digest, List, Patch, JG-F, Raw | Digest, List, Patch, JG-F, Raw |
| k20 | Digest, Patch, Raw | Digest, Patch, JG-F, Raw | Digest, List, Patch, JG-F, Raw |
| b64 | Digest, List, Patch | Digest, List, Patch, JG-F, Raw | Digest, List, Patch, JG-F, Raw |
| b128 | Digest, List, Patch | Digest, List, Patch, JG-F, Raw | Digest, List, Patch, JG-F, Raw |
| b256 | Digest, List, Patch | Digest, List, Patch, JG-F, Raw | Digest, List, Patch, JG-F, Raw |
| b512 | Digest, List, Patch, Raw | Digest, List, Patch, JG-F, Raw | Digest, List, Patch, JG-F, Raw |
| b1000 | Digest, Patch, Raw | Digest, Patch, JG-F, Raw | Digest, List, Patch, JG-F, Raw |

**Decision.** For a short evidence window, keep the direct patch as the practical compressed baseline. It needs about 40% of JG-F’s index bytes and 39% of its maintenance tokens. When preservation outweighs storage and retrieved context is plentiful, use raw dialogue. JG-F is an intermediate choice when its extra ten preservation points over the patch justify the added cost. Within the text cap, prefer the digest for cheaper, fresher summaries. The capped list can be useful for older facts but fails to absorb later ones.

**Next experiment, unrun.** Keep the exact stored states frozen. On development histories test question-only reranking plus a small allowance for adjacent records against plain dense search at 256 and 512 tokens. Charge all returned neighbors and any new keys. Include raw and both uncapped memories. Measure whether it recovers split evidence at unchanged payload cost. For the 1,000-token cap, the next construction experiment should address oversized updates and new-fact admission first. No optimizer can select a passage absent from storage. The current comparison does not establish the effect of a new ranker or prove a universal lower bound on compression.

## Reliability and exclusions

The facts come from LoCoMo questions, reference answers, original citations and checked surrounding dialogue. Independent reference authors corrected malformed citations, used alternatives where available, and wrote an exclusion reason when the full answer lacked textual support. The 1,986 original questions include 1,354 eligible positives, 186 exclusions and 446 adversarial items. Of the positives, 151 have alternative premise sets. The comparison split has 119 such questions, 154 exclusions and 334 foils. Two development foils with no concrete proposition were excluded from affirmative-foil testing. The underlying dialogue is text-only, omitting 1,226 captions consistently.

An independent check on 100 hash-selected positives found 79 with unqualified support and 21 with caveats, including two development references with material gaps. The others include open inference or indirect evidence. Reviewers also revisited all 186 exclusions. One item, conv-44 q56, could be reinstated if the last explicit housing status is assumed to persist. Forty-seven other exclusions were borderline. Twenty-six exclusion checks were self-rechecks. The locked panel is unchanged. The [sensitivity table](tables/review/sensitivity.csv) varies the scoring assumptions.

### Sensitivity of FactRecallAll@5

The last column counts every excluded ordinary reference as a failure. This is a conservative denominator check. The first-route column disallows other acceptable routes. The final conclusions about the patch and the capped methods survive these checks.

| Memory | Primary · 1,001 | Omit flagged · 984 | No open · 930 | First route · 1,001 | All ordinary · 1,155 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Digest | 6.42 | 6.34 | 6.23 | 5.78 | 5.57 |
| List | 7.45 | 7.48 | 7.17 | 7.08 | 6.45 |
| JG-B | 2.90 | 2.97 | 2.86 | 2.77 | 2.51 |
| Patch | 38.27 | 38.05 | 38.38 | 36.45 | 33.28 |
| JG-F | 27.62 | 27.68 | 27.99 | 26.61 | 23.95 |
| Raw | 31.00 | 31.42 | 31.63 | 30.07 | 26.84 |

Three Codex agents read memory packets with method names hidden. Each reference author and primary evidence reader were different for a given history. The primary readers marked **all** visible supporting combinations they found, plus incompatible spans, without seeing rankings or automated decisions. An atom is present only if all passages of a marked witness are visible. A question succeeds if any eligible conjunction is complete and uncontested. The same passages may support several facts. Absent information leaves a gap. Neither IDs, tags, entity overlap nor similarity grant evidence. Date headers normally date a report. Plans, completed events, reporting times and inferred event times are distinguished.

These readings are fallible. The agents share a model family and workspace, had some prior exposure in the construction study, and formatting can reveal method identity. The procedural separation does not provide human review or independent replication. Raw memory missed three positive sets in the review and contained one conflict. Searching for exactly repeated marked spans in the other endpoint memories changed two full-memory decisions out of 6,006 and zero @5 decisions. [Changed cases](tables/review/exact_changes.csv) are retained as a sensitivity analysis.

A second Codex reader saw only the actual returned text and the required claims for 168 post-hoc cases, sampled once per method, history, cutoff and completeness class. Agreement on complete versus incomplete was 81/84 at @5 (κ 0.929) and 80/84 at 256 tokens (κ 0.905). All seven disagreements were original positives marked insufficient in the isolated reading. Attribution, scope and timing were common issues. These balanced-sample proportions do not estimate population accuracy. [Reasons](tables/subsets.csv) · [Sample plan](subsets.py)

### Independent automatic verifier

All states were also scored with the same independent classifier, including intermediate updates for which no complete manual reading exists. The first pass evaluates every distinct within-history atom and passage pair using a DistilRoBERTa NLI model. NLI, lexical overlap and audit-only embeddings nominate single passages and groups of two or three. A separate Qwen3-8B-FP8 verifier sees the claim and those texts, with no question, gold answer field, source identifiers or retrieval ranks. It emits exactly one constrained label token. Conditional scores of at least 0.75 for entailment or 0.95 for contradiction are required. Other cases are insufficient. These thresholds are uncalibrated. The automation can miss distant support and accept underspecified statements.

The original hash sample contains 20 positive questions and four foils per comparison history, each read across six methods before comparison to automatic scores. Atom rows include foil propositions. Precision and recall treat reader-complete as the reference class. κ is binary Cohen agreement. Full three-way confusion matrices and method-level errors are in [reliability.csv](tables/reliability.csv).

| Panel and unit | Cut | n | TP | FP | FN | TN | Precision % | Recall % | κ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| sample atom | full | 1608 | 577 | 222 | 42 | 767 | 72.22 | 93.21 | 0.67 |
| sample positive | full | 840 | 291 | 110 | 22 | 417 | 72.57 | 92.97 | 0.68 |
| sample positive | k5 | 840 | 129 | 89 | 7 | 615 | 59.17 | 94.85 | 0.66 |
| sample positive | b256 | 840 | 139 | 85 | 7 | 609 | 62.05 | 95.21 | 0.69 |
| sample positive | k20 | 840 | 189 | 110 | 11 | 530 | 63.21 | 94.50 | 0.66 |
| sample negative | full | 168 | 0 | 32 | 0 | 136 | 0.00 | — | 0.00 |
| all atom | full | 11874 | 4061 | 1550 | 329 | 5934 | 72.38 | 92.51 | 0.68 |
| all positive | full | 6006 | 2194 | 688 | 190 | 2934 | 76.13 | 92.03 | 0.71 |
| all positive | k5 | 6006 | 1049 | 571 | 90 | 4296 | 64.75 | 92.10 | 0.69 |
| all positive | b256 | 6006 | 1112 | 569 | 89 | 4236 | 66.15 | 92.59 | 0.70 |
| all positive | k20 | 6006 | 1451 | 688 | 131 | 3736 | 67.84 | 91.72 | 0.68 |
| all negative | full | 2004 | 0 | 396 | 1 | 1607 | 0.00 | 0.00 | -0.00 |

**The classifier overcredits incomplete evidence.** In the original question sample it accepted 89 of the @5 failures and missed seven successes. Its @5 precision was 59.17%. Across all 6,006 positive question and method pairs, it detected none of the 16 full-state conflicts as conflicts. It marked the conv-43 conference date as supported and credited the conv-42 cake question before the frosting detail appeared. It accepted 396 of 2,004 foil cases and missed the only foil credited in the primary reading. Do not use it alone to estimate distortion, foil support or the absolute level of historical preservation.

**Method dependence.** These cells show reviewed / automatic percentages for the same final states. The automatic check overestimates full preservation in each compressed memory and underestimates it in raw dialogue. The automatic pass shares the reference definitions, but it makes its own evidence judgments. Use the reviewed comparison for decisions. Automated survival and recovery can also move when a different eligible evidence route becomes available.

| Memory | Full | @5 | @20 | 256 tokens |
| --- | ---: | ---: | ---: | ---: |
| Digest | 9.88 / 26.99 | 6.42 / 18.09 | 9.88 / 26.99 | 5.99 / 15.95 |
| List | 9.03 / 17.81 | 7.45 / 13.16 | 9.03 / 17.04 | 8.01 / 14.37 |
| JG-B | 3.08 / 7.44 | 2.90 / 5.74 | 2.99 / 6.57 | 2.90 / 5.98 |
| Patch | 53.51 / 69.17 | 38.27 / 48.63 | 46.18 / 58.80 | 38.57 / 48.88 |
| JG-F | 63.66 / 74.20 | 27.62 / 40.79 | 39.36 / 52.26 | 31.78 / 45.07 |
| Raw | 99.54 / 93.08 | 31.00 / 35.58 | 50.62 / 52.58 | 32.42 / 37.42 |

### Adversarial and unsupported questions

The 334 comparison foils are evaluated separately for affirmative support. Explicit conflict means the stored text is incompatible with the *foil*, which can be desirable. Silence does not prove a foil false. Some altered questions can still overlap genuine statements. These are counts of supported propositions, without an answer or abstention judge.

| Memory | Full | @1 | @3 | @5 | @10 | @20 | 256 tokens | Conflicts in full |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Digest | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| List | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 2 |
| JG-B | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 5 |
| Patch | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 13 |
| JG-F | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 14 |
| Raw | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 30 |

Only the capped list supports a comparison foil, the conv-50 q163 attribution problem above. The original text does not support the altered claim. A question lacking sufficient source evidence for its supplied answer has no defensible positive target under this design. [Exclusion review](checks/exclusions/REPORT.md) · [Development exclusions](checks/dev_exclusions/README.md) · [Per-question panels](audit/sets/)

## Complete coverage of saved runs

The main comparison covers 1,010 stored outputs. Additional outputs comprise 304 development states, 24 corrected pilot states, 24 failed-format pilot states and 36 one-step ablations. This makes **1,398 saved outputs**. I added 36 deterministic reconstructions of saved verification selections and 272 dated raw prefixes, for **1,706 states**. Every question in each history was searched at every state, with reuse of identical states. Scoring starts only when an entire source route has become eligible and each alternative is gated by its own last evidence session. All ending comparisons below use separate explicit passage readings. [All cuts, categories, percentages, intervals and counts](tables/review/aggregate.csv) · [Every historical state](tables/auto/session.csv)

Development includes two complete 19-session histories. B1s shortens the list. JS uses the joint pool and integer selection. The pilot is conv-41 through session 3 only. B2 adds a direct revision. The first pilot suffered a schema failure and is shown for completeness only. The shared-input ablations and verifier replays cover the third update of three development histories from the original JS prefixes. S2 prioritizes similarity, D2 anchor price, C2 group price. V0 audits all local candidates, V1 and V2 use two signature filters, V3 is the original selective check. These paired outputs do not form independent trajectories. Pilot prompts also differ from the final ones.

### Development endpoints

| Arm | n | Full | @1 | @3 | @5 | @10 | @20 | 256 tokens | 1,000 tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| B1_B | 212 | 17.00 | 8.08 | 11.47 | 11.84 | 13.97 | 16.33 | 13.60 | 17.00 |
| B1_F | 212 | 64.58 | 20.96 | 33.95 | 36.50 | 41.66 | 47.79 | 37.83 | 47.79 |
| B1p_B | 212 | 14.86 | 3.46 | 5.46 | 6.49 | 8.19 | 14.86 | 5.82 | 14.86 |
| B1s_B | 212 | 12.20 | 5.28 | 8.08 | 8.81 | 10.20 | 12.20 | 9.84 | 12.20 |
| JG_B | 212 | 8.74 | 6.32 | 7.05 | 7.05 | 7.05 | 8.08 | 7.71 | 8.74 |
| JG_F | 212 | 68.97 | 21.85 | 27.57 | 29.93 | 34.61 | 42.45 | 33.52 | 47.37 |
| JS_B | 212 | 12.08 | 6.98 | 8.38 | 8.38 | 9.71 | 12.08 | 10.74 | 12.08 |
| JS_F | 212 | 69.27 | 21.49 | 27.57 | 30.30 | 34.25 | 41.66 | 33.52 | 47.67 |
| raw | 212 | 99.27 | 17.79 | 34.12 | 42.50 | 51.25 | 60.29 | 44.26 | 65.09 |

### Corrected three-session pilot

| Arm | n | Full | @1 | @3 | @5 | @10 | @20 | 256 tokens | 1,000 tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| B1_B | 11 | 18.18 | 9.09 | 9.09 | 18.18 | 18.18 | 18.18 | 18.18 | 18.18 |
| B1_F | 11 | 63.64 | 36.36 | 45.45 | 45.45 | 63.64 | 63.64 | 63.64 | 63.64 |
| B2_B | 11 | 18.18 | 9.09 | 9.09 | 18.18 | 18.18 | 18.18 | 18.18 | 18.18 |
| B2_F | 11 | 63.64 | 36.36 | 45.45 | 45.45 | 63.64 | 63.64 | 63.64 | 63.64 |
| C2_B | 11 | 45.45 | 36.36 | 36.36 | 36.36 | 36.36 | 45.45 | 36.36 | 45.45 |
| C2_F | 11 | 27.27 | 18.18 | 27.27 | 27.27 | 27.27 | 27.27 | 27.27 | 27.27 |
| JS_B | 11 | 45.45 | 18.18 | 36.36 | 36.36 | 45.45 | 45.45 | 45.45 | 45.45 |
| JS_F | 11 | 54.55 | 0.00 | 18.18 | 27.27 | 45.45 | 54.55 | 36.36 | 54.55 |
| raw | 11 | 90.91 | 45.45 | 72.73 | 81.82 | 81.82 | 81.82 | 81.82 | 90.91 |

### Failed-format endpoints

| Arm | n | Full | @1 | @3 | @5 | @10 | @20 | 256 tokens | 1,000 tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| B1_B | 11 | 18.18 | 9.09 | 9.09 | 18.18 | 18.18 | 18.18 | 18.18 | 18.18 |
| B1_F | 11 | 54.55 | 18.18 | 36.36 | 36.36 | 54.55 | 54.55 | 36.36 | 54.55 |
| B2_B | 11 | 18.18 | 9.09 | 18.18 | 18.18 | 18.18 | 18.18 | 18.18 | 18.18 |
| B2_F | 11 | 54.55 | 18.18 | 36.36 | 45.45 | 54.55 | 54.55 | 45.45 | 54.55 |
| C2_B | 11 | 27.27 | 9.09 | 27.27 | 27.27 | 27.27 | 27.27 | 27.27 | 27.27 |
| C2_F | 11 | 81.82 | 36.36 | 63.64 | 63.64 | 72.73 | 72.73 | 63.64 | 81.82 |
| JS_B | 11 | 27.27 | 9.09 | 27.27 | 27.27 | 27.27 | 27.27 | 27.27 | 27.27 |
| JS_F | 11 | 81.82 | 36.36 | 63.64 | 63.64 | 72.73 | 72.73 | 63.64 | 81.82 |
| raw | 11 | 90.91 | 45.45 | 72.73 | 81.82 | 81.82 | 81.82 | 81.82 | 90.91 |

### One-step selection ablations

| Arm | n | Full | @1 | @3 | @5 | @10 | @20 | 256 tokens | 1,000 tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C2_B | 59 | 41.61 | 22.61 | 31.70 | 32.98 | 39.04 | 41.61 | 39.04 | 41.61 |
| D2_B | 59 | 41.84 | 18.76 | 29.14 | 29.14 | 39.28 | 41.84 | 39.28 | 41.84 |
| JG_B | 59 | 44.64 | 25.64 | 34.73 | 36.01 | 39.04 | 44.64 | 42.07 | 44.64 |
| JS_B | 59 | 43.12 | 24.13 | 33.22 | 34.50 | 37.53 | 43.12 | 40.56 | 43.12 |
| S2_B | 59 | 43.12 | 25.41 | 34.50 | 35.78 | 40.33 | 43.12 | 41.84 | 43.12 |
| raw | 59 | 96.97 | 36.01 | 59.09 | 64.69 | 75.06 | 81.93 | 69.00 | 90.33 |

### Reconstructed verification choices

| Arm | n | Full | @1 | @3 | @5 | @10 | @20 | 256 tokens | 1,000 tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| V0 | 59 | 35.55 | 17.02 | 25.87 | 27.16 | 34.27 | 35.55 | 34.27 | 35.55 |
| V1 | 59 | 37.06 | 21.10 | 28.67 | 31.47 | 31.47 | 37.06 | 31.47 | 37.06 |
| V2 | 59 | 49.18 | 26.11 | 38.00 | 38.00 | 42.31 | 49.18 | 43.59 | 49.18 |
| V3 | 59 | 43.12 | 24.13 | 33.22 | 34.50 | 37.53 | 43.12 | 40.56 | 43.12 |
| raw | 59 | 96.97 | 36.01 | 59.09 | 64.69 | 75.06 | 81.93 | 69.00 | 90.33 |

The patch also led the joint uncapped methods at five passages on the two development histories, where raw was stronger still. JS-F and JG-F had similar results there. No full, seven-history comparison of alternative price rules exists, so these small diagnostics cannot identify a universally preferable optimizer.

## Reproduction and evaluation cost

The constructor never received these references or questions. The retriever takes the original question unchanged and uses a single pinned all-MiniLM-L6-v2 CPU encoder with mean pooling, L2 normalization and exhaustive inner product. Query vectors use float32. Document vectors use float16 with float32 arithmetic at search. Stable ties use stored order. Every nonempty line is one passage unless it exceeds 96 Qwen tokens. Such lines split into successive nonoverlapping chunks near 64 tokens with sentence or word boundaries. Headers are never copied. The raw baseline uses date, speaker and normalized utterance text per line. Only the actual text of a passage is embedded. The same rule applies to every method.

The independent index test re-tokenized 189,270 endpoint payloads across the ten retrieval cuts, rechecked 101 packed indexes and checked all state strings. Main costs reflect live retrieval from saved endpoint indexes. The one-step replay latency values in the cost files combine question encoding and measured rank time, without a second online deployment replay. Query vectors, scores, annotations and duplicated archive files are research artifacts excluded from deployment.

For efficiency, the original index run batched identical record texts across snapshots, with no cross-record attention. A second chronological build used only the preceding memory and new text. FP16 rounding can depend on batch composition. Out of 325,796 chronological searches, 26 changed the membership of at least one tested prefix. The largest observed endpoint component difference was 0.0001220703125. This affected 0 reviewed status decisions and 0 automated status decisions across all eleven cuts. [Causal replay check](tables/causal.csv) · [Changes](tables/causal_changed.json)

### Offline costs on the DGX Spark

- DistilRoBERTa processed **3,286,280** distinct within-history pairs, 151,039,002 unpadded tokens in 339.00 seconds of measured scoring intervals. A superseded conv-49 screen added 319,718 pairs, 14,395,345 tokens and 32.27 seconds before the reference lock. Model startup and network transfers are separate.
- CPU audit embeddings and candidate nomination took 201.19 and 5.81 seconds respectively. The final pool contained 53,292 singles, 15,215 pairs and 7,751 triples.
- The 8B verifier processed **76,258** unique prompts once and emitted 76,258 label tokens. It reported 40,718,705 input tokens including 35,932,720 reused through prefix caching. The classified groups occurred in 1,112,648 state and claim combinations before eligibility filtering. This counts opportunities to reuse decisions, without assuming a per-retrieval model call.
- Classification intervals totaled 1593.43 seconds. The logged process wall time was 1799.761 seconds including 206.2 seconds of startup. These elapsed times include scheduling effects. Codex reading effort was unmetered. There were no paid inference services. [Cost accounting](tables/offline.csv) · [Classifications](decisions/) · [Runtime log](judge1.log)

All comparisons are retrospective. The original text, reference definitions, thresholds, stored states, scores and observed failures are frozen in the archive. Citation and data terms follow Maharana et al., *Evaluating Very Long-Term Conversational Memory of LLM Agents*, ACL 2024, [LoCoMo data manifest](assets/data_manifest.json), [CC BY-NC 4.0](assets/LICENSE.txt).
