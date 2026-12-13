# A longer context can hide a broken retrieval decision

**Keep the existing real-world baselines. Do a small controlled follow-up on ambiguous retrieval before funding larger training.** The clearest result is a way to test what an improvement means. There is no demonstrated new lifelong-memory algorithm here.

Suppose one request asks about the pet of a mentor’s project partner and another asks about the pet of a project partner’s mentor. The words can be identical as a multiset. If the ranker cannot see their order it sends the same evidence to both requests. Two things can make this look successful. The people at the ends of the two paths can coincide. Enough space can also let the ranker include both routes in the same response.

## What held up

On a separate test of 160 mirrored pairs from 24 new histories, every individual route fit in 80 tokens. No pair of routes fit together. Word-count and adjacent-phrase models got exactly half the questions. A manually supplied order rule with the same hidden-layer weights got all of them using the original wording. At 128 tokens the policy that sent both predicted routes recovered **84.86%** while still unable to choose between the questions. It achieved full recall on each of the 110 pairs whose evidence fit together and half on each of the other 50. The percentage averages histories equally. Pooling pairs gives 84.38%.

On ordinary questions from the same histories the special order rule changed **zero** top-20 lists. Its vocabulary omitted “teammate.” Earlier replication had shown 98.85% versus 96.25% on familiar wording. Distinguishing the two tests matters. A diagnostic can expose the need for order even if a specific repair has poor coverage.

## Which method to use

With a reliable typed schema and directed edges, keep the deduplicated dated facts. Use the small linear query interpreter to score legal paths, then emit unique records in descending path order. At 80 tokens it delivered **73.96%**, essentially tied with sorting by estimated record inclusion at **73.85%**. The two differ by one successful question out of 960. Prefer the list for this simulator because it is simple, has lower measured query cost and performed better at 48. Neither learned graph extraction.

With unstructured dialogue, retain the earlier strong raw-pair baseline where storage permits. Keep the event and atomic alternatives as distinct storage choices. In this retrospective replay, raw pairs reached **63.08%** at 256 tokens. The new text policy yielded **43.79%** there with a BM25 base. On MuSiQue, both primary intervals versus BM25 included zero. Applying the intervention to existing E5 scores hurt all three memories. These data provide no basis to deploy that change.

## Storage and computation

Changing from row-major to column-major serialization reduced packed bytes from 1,227.17 to 1,023.13 per history (**16.63%**) with identical BM25 top-20 records and first-completion costs on all 960 questions. Both preserved 146 unique tuples, or 14.27 tuples per 100 bytes for columns versus 11.90 for rows. The column version used 2,966.54 serialized tokens, compared with 3,077.75. Both delivered the same printed sentences to the reader. Maintenance over twelve updates cost 2.32 ms for columns versus 2.39 ms for rows. This is a lossless layout effect with a fixed grammar. Combining the layout with the linear list is plausible and untested.

The [observed Pareto sets](tables/frontier.csv) compare full factual retention, complete delivery at 80, text tokens, packed bytes and global array and vocabulary bytes within each access class. Extra columns include warm search, then write and index times. The storage versus delivery frontier for BM25 formats contains column storage and typed ordinal-date emission. The latter delivers more records within the same budget and assumes an exact date decoder. For typed programs the list and manual grammar remain on the quality frontier. Single-prediction linear costs 0.179 ms against 0.400 ms for the list. Inclusion mass is one item behind the list and slightly slower in this run. Pareto membership is sensitive to tiny differences. The paired test still treats them as tied.

## Limits of the conclusion

A list beats a single linear prediction by 16.98 points on the shifted synthetic questions, but 124 of 163 gains were one-hop. It recovered only 32.50% of multi-hop demands. The strongest apparent trick is mostly a fallback for uncertain local predictions. The graph and language shifts come together. No evidence establishes a broad semantic compression gain, a learnable general memory writer or improved downstream reasoning.

The ledger covers 107 development comparisons plus 14 diagnostic contrasts. The shared probes, parameter runs, calibrations and validation repetitions are separately accounted. This is a private, AI-authored experiment with retrospective natural-language evidence. [See the primary numerical table](RESULTS.md), [paired mechanism](MECHANISM.md) and [transfer results](transfer/RESULTS.md).
