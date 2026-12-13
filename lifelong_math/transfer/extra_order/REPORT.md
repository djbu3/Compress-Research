# Session diversity fails the aggregate repair test

Under the [prospective follow-up lock](LOCK.md), delivering one hit from each session before the second hit from any session **helped when every marked message was its session's leading hit**. It failed to repair the aggregate retrieval deficit on exposed LongMemEval-S histories. The offline strata require labels and cannot select an order at deployment.

## Exact measurements

All 420 positive histories are from the preceding clock-eligible split. We reused the pointwise lexical scorer with uniform IDF, reference length 100, k1=1.5 and b=.75. Independent message admission retains each message with probability p. Shared admission tosses one coin per session. Each retrieval uses a strict prefix. Table entries are percentages of complete annotated message conjunctions, averaged over histories after integrating admission randomness exactly. Changes and paired 95% bootstrap intervals are in percentage points. There were 4,000 resamples of histories, seed 3721. These intervals are descriptive. Position coverage does not certify semantic completeness.

| p | Budget | Histories | Independent | Shared | Shared with diversity | Change vs shared | Change vs independent |
| --- | --- | --- | --- | --- | --- | --- | --- |
| .5 | 256 tokens | All 420 | 13.067 | 11.586 | 11.188 | −0.398 [−1.242, 0.404] | −1.879 [−2.759, −1.055] |
| .5 | 256 tokens | 164 all leading | 27.089 | 26.315 | 28.651 | +2.337 [1.297, 3.488] | +1.563 [0.876, 2.326] |
| .5 | 256 tokens | 256 others | 4.085 | 2.151 | <0.001 | −2.151 [−3.325, −1.143] | −4.085 [−5.380, −2.917] |
| 1 | 256 tokens | All 420 | 26.190 | 26.190 | 26.429 | +0.238 [−2.143, 2.381] | +0.238 [−2.143, 2.381] |
| 1 | 256 tokens | 164 all leading | 59.756 | 59.756 | 67.683 | +7.927 [3.659, 12.195] | +7.927 [3.659, 12.195] |
| 1 | 256 tokens | 256 others | 4.688 | 4.688 | 0 | −4.688 [−7.422, −2.344] | −4.688 [−7.422, −2.344] |
| .5 | Top 5 | All 420 | 20.665 | 20.029 | 14.321 | −5.707 [−7.060, −4.462] | −6.343 [−7.726, −5.078] |
| 1 | Top 5 | All 420 | 48.571 | 48.571 | 34.762 | −13.810 [−17.381, −10.238] | −13.810 [−17.381, −10.238] |

At p=.5, the 100 singleton histories whose mark led its session improved from 33.715% to 34.263% at 256 tokens. The other 65 singletons fell from 6.394% to below 0.001%. The 32 histories with at least two marks in one session necessarily require a nonleading record. Their 256-token probability fell from 0.310% to below 0.001%. An exact value printed as zero at fixed precision can still be a small positive probability.

See [summary.csv](summary.csv) for every budget, stratum and paired interval, and [cases.csv](cases.csv) for the underlying per-history expectations. The no-diversity p=.5 independent and shared results matched all the previous fixed-order calculations within 1e-9. The all-leading and other contributions to the aggregate p=.5 change were approximately +0.912 and −1.311 points, respectively. The latter offset the former. This experiment does not establish an effect for adaptive BM25 corpus statistics, semantic rerankers or altered memory representations.

## Proof and limitations

Let i be a stored record in the stable order from the original question and text alone. Its depth is one plus the number of earlier records from its session. Sort stably by increasing depth, preserving original ties. This takes linear time given the original order by appending to an expandable vector of depth buckets.

For a singleton whose depth is one, the new prefix through that record contains precisely the depth-one members of the old prefix. No record has been added, and all costs are positive. Thus any old success remains a success under both record and token budgets. The improvement is strict exactly on realizations where the old prefix exceeded the budget and the new one fits. The same argument applies to an entire conjunction when every required record is at depth one. The last required hit remains the same, all marks remain in the shorter prefix, and realizations missing a mark fail under both orders.

For a depth-two target, either direction is possible. Write A1 and A2 for two lexical hits of the same session. With unit costs and budget two, order A1,A2,B1 loses target A2 after diverse ordering. With budget four, order A1,B1,B2,B3,A2 gains target A2 because its new position is four. More generally, reaching any nonleading target requires paying at least the cost of the first hit in every retained session plus that target. With S retained nonempty sessions, top k cannot reach it when S≥k. Small contexts and many long first hits make this restriction severe.

For whole-session thinning, deleting sessions cannot affect within-session depth or pointwise score of any survivor. Hence restricting a precomputed diverse order and computing the diverse order from retained records yield the same permutation. This equality enables offline use of cached ranks. It would fail for independent record deletion if omitted predecessors changed depths. We evaluated independent deletion only with original order.

At p=.5, for a given full-population order let the prefix stop at its final mark. For each session g let c_g be its cost through that cutoff, and let G be the sessions containing marks. The probability of retrieving all marks at budget B equals p raised to |G| times the sum through degree B−Σ_{g∈G}c_g of the polynomial product over g outside G of (1−p)+p z^c_g. The coefficient sum is zero when the residual is negative. The code uses the parent truncated polynomial routine. At p=1 the code counts prefix costs directly.

## State, verification and reproducibility

The deployed implementation in [order.py](order.py) accepts only serialized retained bytes and the question. The already charged one-character size delimiter distinguishes a new session from another record in the previous session. Every date, role and body byte is retained verbatim. We validated 16 actual byte states from the first eight retrospective cases at p=.5 and 1. Both orders reproduced all retained text in the predicted order, matched storage bytes and token charges, and passed all four token prefix checks. No persistent indexes or original IDs are used. The all-record median extra reorder time over 420 histories was 184.1 microseconds after scalar ranking. [replay_bytes.csv](replay_bytes.csv) has individual decoding, lexical ranking and dual-order execution times in milliseconds, excluding tokenizer checks. Shared storage is unchanged by retrieval order.

From the transfer folder with its original environment, run

```bash
cd extra_order
bash run.sh
bash check.sh
```

The first command script uses existing shape, order, pointwise, pointwise_risks and frozen inputs. The second also requires the original corpus and tokenizer at the paths documented by the [parent replay instructions](../README.md). Only this subdirectory receives output. A fixture initially put the wrong depth-two hit first, failing before evaluation. We corrected the expected order to preserve original ties and reran. All 100 random small-instance exhaustive comparisons, sign checks and byte fixtures passed. Total CPU for all three invocations including the failed test was 23.57 seconds, with maximum per-process RSS of 180,948 KiB. The [command log](commands.log), [timings](cost.log), [initial test failure](fixture_failure.log), [evaluation output](output.log) and [byte checks](check.log) are preserved. No model calls or new semantic judgments were made.
