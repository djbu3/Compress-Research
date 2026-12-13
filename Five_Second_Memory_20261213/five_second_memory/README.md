# What does a higher memory retrieval score mean?

[Offline report](REPORT.html) · [Interactive explorer](EXPLORER.html) · [Decision](FINDING.md) · [Study log](LOG.md) · [Ledger](LEDGER.csv) · [Reproduce](COMMANDS.md)

This private study asks whether improving complete retrieval requires a better representation of the question. **An ambiguous representation can do better simply by sending enough evidence for multiple interpretations.** A controlled change in graph topology and a token-by-token budget test distinguish that effect from understanding order. The test measures the behavior of a retrieval system. It makes no inference about a downstream reader's answer.

| Frozen system | Complete at 80 | Multi-hop | Temporal | Personal premise | Mean search |
|---|---:|---:|---:|---:|---:|
| BM25 | 10.31% | 0.00% | 15.00% | 14.17% | 0.048 ms |
| Text walk with delayed date matching | 33.65% | 0.00% | 67.92% | 32.50% | 0.630 ms |
| Supervised linear, single prediction | 56.98% | 27.08% | 76.67% | 75.83% | 0.179 ms |
| Same linear weights, exact predicted objective | 68.44% | 26.67% | 80.83% | 75.42% | 0.677 ms |
| Same weights, rank records by inclusion mass | 73.85% | 32.08% | 87.50% | 75.83% | 0.453 ms |
| Same weights, list whole routes in predicted order | 73.96% | 32.50% | 87.50% | 75.83% | 0.400 ms |

The 24 held-out synthetic histories have 960 questions. All six rows preserve 100% of the observed signed facts in 3,077.75 text tokens or 1,227.17 packed bytes per history. The four supervised rows use hand-supplied graph execution and 640 training examples. The list and inclusion-mass rules tie by the registered criterion. The text walk failed the natural transfer requirement.

![Exact limits on mirrored pairs](limits.svg)

## Archive guide

* [Protocol](PROTOCOL.md), [last lock](FINAL-LOCK.md), [histories](WORLDS.md), [baselines](BASELINES.md) and [mechanism](MECHANISM.md) define the evidence, comparisons and failure tests.
* [Results](RESULTS.md), [per-history table](tables/hidden_by_history.csv), [paired tests](tables/paired.csv), [mirrors](tables/mirror.csv) and [natural transfer audit](transfer/RESULTS.md) are measured. The compressed JSON traces in scores/hidden contain the stored-state hashes and item-level grades. [The research direction](PAPER-IDEA.md) is provisional.
* [Neural controls](neural/README.md), [storage controls](packing/RESULTS.md), [world review](review/WORLD_AUDIT.md), [neural review](review/NEURAL-AUDIT.md), [literature](research/LITERATURE.md) and [focused novelty check](research/ORDER_RELATED.md) explain limitations.
* AI agents wrote, ran and checked the work. There has been no human audit. The local archive contains private source conversations and annotations. Keep it private. No remote Git publication, external inference, new QA generation or paid compute.
