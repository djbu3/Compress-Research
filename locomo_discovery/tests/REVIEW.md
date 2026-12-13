# Evidence evaluation and ranking review

I inspected the local Python sources after freezing my earlier blind readings. I used the local tokenizer and cached values for the checks below. I made no inference calls or changes to the implementation, results or prior reviews. The unit suite reads files from the project root, runs with a 40 CPU-second process limit and does not write results.

```sh
cd /home/seokjoo/locomo_discovery
time ./run tests/test_core.py
```

The final run passed 13 checks in 2.45 seconds wall time including startup, with 2.33 user CPU seconds and 0.12 system CPU seconds. The earlier 12-check run also passed. The final suite adds a numerical sensitivity check.

## Findings

* The rank-threshold logic in `judge.answers` matched a direct independent test for sets of available records across 96 random examples with conjunctions, alternative routes, conflict, partial credit and retrieval limits. Empty selection, exact budget exhaustion, an oversized first record, and competing witnesses were checked separately. The prefix stops before the first record that does not fit, even when a cheaper record exists later.
* I replayed **736 cached BM25 audit rows** for development conversation 26 across raw_all, event_density1000, atom_diverse1000 and raw_fifo1000. Using the saved memories and annotations, I rebuilt original position maps, reconstructed the complete sets of witnesses and tested each retrieved set directly. Saved ranks through the maximum cut, cut lengths, costs and all verdicts agreed. On 228 sampled payloads I encoded the entire newline-terminated prefix and matched its summed charge. Each capped memory fit 1,000 tokens, including the packed date headers. The replay uses the project's lexical implementation and independently checks verdicts. It does not assess whether the underlying annotations are correct.
* All **1,793** query indices in the two development and seven test jobs aligned exactly with their benchmark questions. The job projections contained history ID, question strings and record lists with hashes. The storage path takes current dialogue, serialized prior state and writer output. I saw no evaluation questions, answer labels, historical fact ledger or witness identifiers entering the storage path. The score script loads annotations for grading, while the ranking functions receive deployed text, queries and model caches. A synthetic change to unrequested single and pair logits had no effect on the four exchange rankers. This is source and cache inspection, not a formal security guarantee.
* The 384-dimensional vector byte payloads at 1, 4, 8 and 16 bits independently decoded back to the ranking vectors. The size check includes per-vector half-precision scales where applicable. These tests cover the dimensions and input dtype used by the cache.

## Fallback ranking precision

The reviewed `policies.shortlist` and the local pair fallback in `live.py` calculate a large negative value plus 0.01 times the base score outside the reranking shortlist. In float32 this discretizes the tail in base-score increments of about 0.0977. For example, 0.30, 0.32 and 0.33 all produce the same fallback value, and stable ordering favors the earliest record. Selected candidates retain their original logits. A prefix that ends within the reranked pool is unaffected.

I recomputed just the fallback arithmetic in float64 with the same cached hybrid shortlist and CE logits from raw_all, event_all and atom_all on development conversations 26 and 30. Each row represents the same 636 positive question and arm combinations. These are sensitivity checks. Gains and losses denote transitions into or out of complete support relative to float32.

| CE width | Budget | Prefixes entering tail | Changed record sets | Gains | Losses |
|---:|---:|---:|---:|---:|---:|
| 8 | 256 | 428 | 111 | 1 | 0 |
| 16 | 256 | 0 | 0 | 0 | 0 |
| 32 | 256 | 0 | 0 | 0 | 0 |
| 8 | 1000 | 636 | 365 | 1 | 1 |
| 16 | 1000 | 636 | 365 | 1 | 1 |
| 32 | 1000 | 425 | 276 | 1 | 0 |

The main 256-token results at width 32 were unaffected in this development check. Keep the measured tie policy explicit. A future implementation could sort on shortlist membership and score separately to retain the original fallback ordering. The sensitivity counts do not generalize to all methods, test cases or budgets.

## Interpretation and remaining limits

* The evaluator credits the availability of all records in a witness. It does not model a reader's ability to reorder passages, infer pronouns or recognize that an intermediate passage was removed. Its remapping allows any in-order occurrence of identical text, with distinct positions required for repeated evidence within a witness. That equivalence can be questionable for context-dependent duplicates. An aggregate scan found affected witness positions in B1_F for history 30 and JG_F for 47 among the core arms. No duplicate occurrence appeared in a witness for raw_all, event_all or atom_all across the two development and seven test histories.
* A contradiction overrides support for the same atom. An uncontested complete alternative still gives E. In the absence of a complete route, any contradicted premise makes the status C, even with another incomplete, uncontradicted route. Interpret C as an observed conflict on a candidate route. It need not refute every possible route. Likewise, the summary column called conflict counts failed retrievals from a conflicted **stored state**. It does not count contradictions within the retrieved text. Evidence can occasionally become uncontested when a conflicting record is omitted.
* The secondary reading in `second.py` uses the selected record set sorted by original position. Its verification asserts membership at the 256-token cut. The reader order can differ from delivery rank. This measures semantic support in the set, without validating answer generation or serving latency.
* I did not exercise empty-memory neural ranking, independently reproduce GPU outputs, regrade the annotation panels or verify every cached experiment. A completely empty deployed state may require separate handling in ranking code that normalizes or takes minima of empty arrays. The direct empty-selection tests apply to the judge.
