# Learning to compose directed retrieval actions

The [registration](PLAN.md) and [twenty contrasts](predictions.tsv) were fixed before any neural pilot ran. Local commits 113093f and 4dadb8f identify the plan and initial implementation. These are supervised **query interpretation** tests with a provided graph executor. Neither model learning nor graph construction uses a future history. They do not show that a neural net extracts a graph from free conversation. I wrote and checked these programs as an AI agent. No independent human reviewed them.

## Learned and supplied information

The training set has eight synthetic histories and two wordings, yielding 640 query examples. Training receives a sequence of up to two role labels followed by one terminal relation and its polarity. Dated alternatives have identical supervisory programs, which the fitter checks. The role choices are stop, mentor and partner. The terminal vocabulary has ten classes. A whole-program comparator scores the 70 legal role-prefix and terminal combinations together. Each model obtains a training-only feature vocabulary. The default normalizes the unigram count vector to unit length after replacing observed names and numerals with shared placeholders.

At deployment, only the visible question enters that classifier. An external executor anchors the named person by matching a stored subject. It follows predicted edges in the index built from visible reports, choosing the cheapest equivalent report with document position as a tie-breaker. A stop terminates traversal. The terminal action selects a matching report or matches explicit calendar dates for the base relation. The remainder of the ranking uses BM25. No held-out alternative path, class, answer, question identity, hidden graph or session history enters this procedure. Graph index construction is measured. Only the atomic stream is persisted per history.

The linear model has three softmax heads with 3, 3 and 10 outputs. The hidden model adds 32 tanh units. Phrase variants append adjacent word pairs. Joint predicts one complete program. Hard reweights training examples once after 24 steps using residual summed cross-entropy plus a 0.05 floor, normalized to mean weight one. It trains for exactly the same 48 updates of 96 examples as the uniform version. Marginal uses the same linear parameters and enumerates legal paths, accumulating predicted inclusion mass for each report and using lexical scores to break ties. This differs from simply executing the three independent modes. A stop in the latter can suppress an otherwise predicted second role. Marginal does not conserve the full product mass of invalid programs. Its ordering is unchanged by normalizing by the total legal mass.

## Development results

The four development histories use seeds 2000–2003. Each was tested with 40 questions in two wordings. These are 320 paired evaluations across four histories. The observed atomic state averaged 3,053.25 tokens and 1,225.75 bytes. Every tested model preserved all required evidence in storage. Differences below measure retrieval alone. Reported numbers are percentages of complete routes retrieved within 80 tokens at the initial rate and seed.

| Method | Parameters | Plain | Paraphrase | All | Multi-hop |
|---|---:|---:|---:|---:|---:|
| BM25 | 0 | 30.63 | 13.75 | 22.19 | 0 |
| Original schema | 0 | 100 | 26.25 | 63.13 | 50.00 |
| Expanded grammar | 0 | 100 | 100 | 100 | 100 |
| Nearest training example | 0 | 95.00 | 84.38 | 89.69 | 63.75 |
| Whole program | 10,500 | 74.38 | 70.00 | 72.19 | 22.50 |
| Separate linear heads | 2,400 | 91.88 | 83.13 | 87.50 | 61.25 |
| Error weighted | 2,400 | 92.50 | 86.88 | 89.69 | 61.25 |
| Phrase features | 7,120 | 93.13 | 89.38 | 91.25 | 68.75 |
| Hidden layer | 5,328 | 94.38 | 95.00 | 94.69 | 78.75 |
| Hidden + phrase | 14,768 | 94.38 | 95.00 | 94.69 | 78.75 |

Key caveats affect the interpretation. The schema-specific manual decoder can already saturate this setting. The nearest lookup retains a normalized training matrix and labels, amounting to 778,240 bytes plus its global vocabulary. The hidden classifier uses 42,624 bytes of FP64 parameters and 1,711 vocabulary bytes. Training is common across many histories. The comparison with a lexical ranker therefore includes supervision and an executor. Comparing hidden versus linear or phrase versus linear additionally changes parameter count. Shuffling only the targets after initialization, changing graph direction during execution, and switching the curriculum are more closely matched controls. The label shuffle uses the same optimizer and initialization seed.

The 23 initial conditions and 15 stability jobs took 40.12 seconds combined wall time, median 1.04 seconds, range 0.89–1.32 seconds per process. This excludes separate implementation smoke tests and generating the summary. CPU time is measured in single-threaded processes including startup. The largest process peak RSS was 164,728 KiB. In addition to 24 finite-difference tests with nonzero gradients on a random fixture, the pilot tracked whether every weight obtained a nonzero derivative during training. See [model-level metrics](models.csv) including initialization, learning rate, training cost and unused parameter counts. Repeated rows in [the contrast ledger](ledger.jsonl) reuse a measured baseline or method. Summing contrast times would double count these jobs.

Over two rates and two random initializations, hidden ranged from 91.56 to 94.69%, hidden plus phrase from 93.44 to 94.69%, phrase from 78.75 to 91.25%, linear from 68.13 to 87.50%, and error weighted from 75.63 to 90.31%. A difference at the lower rate can include unequal convergence. Only one optimization length was tested. These ranges summarize the same development histories. The most defensible comparison uses the original rate and seed and separate histories.

## Reproduction

Use the repository root and checksum the frozen training artifacts before the adapter tests.

~~~bash
bash neural/jobs.sh smoke
bash neural/jobs.sh dev
bash neural/jobs.sh sensitivity hard
sha256sum --quiet -c neural/weights.sha256
bash neural/repro.sh smoke
bash neural/repro.sh rep
~~~

The job runners skip saved complete development and replication jobs. To start from scratch use a private scratch copy without the generated dev, tiny, smoke, rep and logs directories or generated ledgers. Training records measured times inside JSON metadata, so checksums of new run metadata will differ. After a new training run write its own manifest before using the new copy's adapter.

~~~bash
sha256sum neural/dev/*.npz neural/dev/*.json >neural/weights.sha256
~~~

The original manifest identifies the exact registered artifacts. The smoke check refits all ten replication models from allowed graphs and compares arrays. The semantic comparison is at the record level through the shared evaluator. There is no answer generation. Saved files in dev contain coefficient arrays, model settings, and gzip-compressed item and history reports keyed by wording. Values are fractional in the CSV and JSON files, percentage points in the table.

## Replication on new histories

The [model summary](rep/summary.csv) and [paired differences](rep/paired.csv) cover seeds 4000–4003, 4040–4043 and 4080–4083 in the two development graph families. Each of the 12 histories has 40 questions repeated with two wordings. The independent units for uncertainty are histories. The recorded standard error divides the sample standard deviation of the 12 per-history paired differences by the square root of 12. Each difference averages both wordings first. The directional screening threshold in beat.py is exploratory and does not control a family-wise error rate. Vocabulary and parameters come from the original training graphs with seed 810 and learning rate 0.035. Inference used the adapter in commit f587ff0. Each row used the same fully preserved atomic memory averaging 3,037.08 tokens and 1,235.17 serialized bytes per history.

| Method | 80 tokens (%) | 128 tokens (%) | 256 tokens (%) | Multi-hop at 80 (%) | Mean retrieval (ms) |
|---|---:|---:|---:|---:|---:|
| Original schema | 63.85 | 67.81 | 70.94 | 50.00 | 0.105 |
| Whole program | 75.10 | 75.21 | 76.98 | 32.08 | 0.174 |
| Linear heads, report marginals | 86.46 | 96.35 | 99.38 | 55.83 | 0.682 |
| Linear heads, one program | 87.92 | 87.92 | 88.54 | 62.08 | 0.178 |
| Nearest training example | 88.85 | 88.85 | 89.58 | 63.33 | 0.200 |
| Error weighted | 90.31 | 90.31 | 91.04 | 65.42 | 0.187 |
| Phrase features | 90.94 | 90.94 | 91.77 | 68.33 | 0.224 |
| Hidden layer | 96.25 | 96.25 | 96.88 | 85.00 | 0.193 |
| Hidden + phrase | 96.46 | 96.46 | 97.08 | 85.83 | 0.207 |
| Expanded grammar | 100 | 100 | 100 | 100 | 0.158 |

The hidden layer improved over linear by 8.33 percentage points at 80 tokens (SE 0.54). Its 7.40-point lead over nearest-example retrieval came primarily from alternate wording (+14.17 points versus +0.63 on plain questions). Every residual hidden-layer failure at that budget was multi-hop. Adding phrase features to the hidden layer changed the score by only +0.21 points (SE 0.21). Separate linear heads led the whole-program classifier by 12.81 points (SE 1.22). The error weighting gain over unweighted linear was +2.40 points (SE 1.01), with gains in each wording. These depend on a single frozen training realization and a small grammar.

The marginal comparison was negative at 80 tokens (−1.46 points, SE 0.40). At the two higher budgets its ranking improved on linear by 8.44 and 10.83 points respectively. This is an exploratory observation. It changes both which reports are selected and how many are promoted above lexical fallback. The cost of full path enumeration is visible in the latency column. A fair follow-up would compare both rankings to alternative multiple-program decoders under the same budget, with the same legal path pool and weights.

Ten replication jobs took 19.28 seconds combined wall time, range 1.72–2.39 seconds per job, peak 163,988 KiB per process. The reporting job took an additional 0.64 seconds. Exact invocation traces and GNU time outputs are in logs. Each compressed file in rep contains both wordings, each history and each item. The smoke audit reproduced frozen arrays and found identical recorded rankings after changing all evaluation labels on one smoke history. The separate tiny_ledger.jsonl checks only the reporting schema. It has placeholder timings and the development training-seed list. The tiny fits actually used one four-history training block. Use ledger.jsonl and models.csv for the development estimates.
