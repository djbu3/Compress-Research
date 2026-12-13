# Lexical exceptions and compression prediction

Run from the experiment root with the frozen private archive mounted.

```sh
./measure slots ./run src/slots.py
```

The run took 9.10 seconds wall time, 8.20 user and 0.47 system, with 169,536 KiB peak RSS and zlib 1.3.2. It reused stored embeddings and labels, with zero new model calls. The hypotheses and directional criteria are in [PLAN.md](PLAN.md). These are retrospective exploratory tests. Preserve the two private judgment files, per-history CSVs and all pair files outside public releases.

## 23. Which kinds of evidence survive?

For each of the 1,645 distinct reference atoms participating in a positive path, count support if at least one complete positive witness survived and no negative witness survived. Include all listed eligible paths, deduplicating atom IDs within histories. The table shows percentages averaged equally over seven histories. Slot tags overlap. Numeric tags exclude recognized calendar dates. Roles include relationship words. All five columns use rough textual cues, so type-specific comparisons can reflect differences in the underlying events or in how the reference atom was written. For example, “one” can have a nonnumeric sense.

| Memory | All | Time (465) | Quantity (71) | Role (232) | Modality (133) | Negation (18) |
|---|---:|---:|---:|---:|---:|---:|
| Raw | 99.73 | 99.03 | 100.00 | 100.00 | 100.00 | 100.00 |
| B1 | 61.10 | 51.22 | 49.74 | 52.70 | 63.81 | 25.71 |
| JG | 70.37 | 63.77 | 63.23 | 71.35 | 69.33 | 66.19 |
| Event | 71.40 | 68.07 | 74.06 | 68.45 | 66.36 | 51.43 |
| Atomic | 84.28 | 80.05 | 84.77 | 86.14 | 82.86 | 73.33 |

Temporal atoms trail other atoms in every compressed memory. For example, B1 supports 51.22% of temporal atoms and 65.01% of the remainder. This test cannot separate total omission of an event from corruption of one temporal attribute. Negation has just 18 examples. Stored annotations may themselves miss valid evidence.

### What does adding a lexical ranker do?

Use all 1,001 positive questions and the archive's full-memory singleton rankings. The hybrid adds within-query standardized BM25 and MiniLM scores. The table gives changes in complete success at 256 retrieved tokens in percentage points. Tags come separately from the original query or from the union of its valid reference paths. Neither set of tags enters construction or retrieval.

| Memory | All | Time query (379) | Quantity query (60) | Time evidence (396) | Quantity evidence (64) |
|---|---:|---:|---:|---:|---:|
| Raw | +14.41 | +21.27 | +7.60 | +18.12 | +8.75 |
| B1 | +1.17 | +5.42 | −1.89 | +3.25 | +1.79 |
| JG | +4.79 | +6.42 | +6.68 | +5.66 | −3.91 |
| Event | −0.51 | −0.28 | −7.26 | −0.34 | −5.27 |
| Atomic | −0.98 | +4.08 | −9.18 | +1.77 | −14.36 |

Raw and JG pass the query-based directional gate. Raw gains on time queries in all seven histories, with a paired 95% bootstrap interval of +17.80 to +24.47 points. Its quantity estimate ranges from −3.37 to +20.36. JG's quantity effect changes sign when tagging evidence instead. Neither event nor atomic improved on quantity queries in any history. A general lexical channel has representation-dependent effects. The narrower idea of invoking exact matching on a protected slot requires a separate intervention.

## 24. Does embedding similarity predict reversible savings?

We used adjacent retrieval records sharing a report date. Both lines had to contain a date header. We omitted 10 raw training pairs and 27 raw evaluation pairs with missing headers due to splitting. Counts for raw, event, atomic respectively were 745, 489, 1,194 training pairs from histories 26 and 30, and 4,216, 2,478, 5,881 evaluation pairs from the seven retrospective histories.

Strip the date and leading whitespace, preserving the body, speaker and trailing newline. Measure joint compression benefit as D(x) + D(y) − D(xy) − D(empty) for the raw DEFLATE stream length D in bytes at level 6. This removes constant stream overhead. Short-stream coding and adaptive Huffman block choices still contribute, so the number is a local proxy. Prefix potential counts removable bytes of an identically spelled ASCII leading word followed by a space, apostrophe or vertical bar. This ignores framing, escapes and tokenization. Both outcomes use the same pairs. Each stored vector includes its original date header.

Fit an intercept and linear coefficients separately per target, arm and feature set. Length includes both byte counts and their minimum. Lexical adds word-set Jaccard and intersection size. The remaining models each add one feature to lexical, either unit-normalized MiniLM cosine, unit-normalized E5 cosine or exact eligible first-word match. Mean squared prediction error in bytes squared is averaged equally across evaluation histories. Lower values are better.

| Target | Memory | Length | Lexical | +MiniLM | +E5 | +First match |
|---|---|---:|---:|---:|---:|---:|
| Joint | Raw | 32.653 | 20.379 | 20.781 | 20.601 | 20.379 |
| Joint | Event | 20.753 | 11.413 | 11.372 | 11.162 | 11.577 |
| Joint | Atomic | 29.023 | 12.944 | 12.902 | 12.745 | 12.742 |
| Prefix | Raw | 0 | 0 | 0 | 0 | 0 |
| Prefix | Event | 5.981 | 6.128 | 5.885 | 5.789 | 0.817 |
| Prefix | Atomic | 6.964 | 6.940 | 6.030 | 6.118 | 1.264 |

E5 passes the joint prediction gate on event and atomic, reducing error by 0.251 [0.123, 0.385] and 0.199 [0.093, 0.314] respectively. Both cosine variants increase average joint prediction error for raw. MiniLM's small apparent gains on event and atomic joint compression have intervals crossing zero. For prefix removal, directly testing the first word dominates. Adding E5 after this check changes error by +0.008 on event and −0.007 on atomic. Exact prefix savings are cheap to compute from the eligible word length itself. There were no eligible repeats on the raw evaluation pairs. These data give little reason to add embedding inference for reversible compression. Semantic condensation by a generator remains untested by this proxy.

## Tables and uncertainty

The aggregate CSVs are support, retrieval and prediction. Corresponding files ending in _hist give the underlying history estimates. The private compressed files give the ID-level tags and support or delivery flags. The pair tables and coefficient table permit checking each regression. Bounds are 2.5th and 97.5th percentiles across 20,000 equal-history bootstrap draws with seed 971. In support they refer to the support rate. In retrieval they refer to hybrid minus dense. In prediction they refer to the paired reduction from the baseline named in each row. Overlapping pairs and repeated questions share histories. The small number of histories and many related screens warrant treating these intervals as descriptive.
