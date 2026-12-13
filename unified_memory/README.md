# Study 10 · Unified revision-capable memory

**Private research · 14 December 2026**

[Decision](FINDING.md) · [Results](RESULTS.md) · [Full tables](analysis/TABLES.md) · [Evidence audit](analysis/ACQUISITION.md) · [Reproduce](REPRODUCE.md)

The experiment compares storing the original conversation, semantically rewriting it and retaining a reversible original alongside a history of bound changes. It uses held-back Taskmaster dialogues, incoming corrections, transfer questions and paired ambiguous and unambiguous descriptions. There is no storage cap. The 192-token limit applies to retrieved evidence in restricted conditions only.

![27B support and strict evidence use on 76 answerable requests](comparison.svg)

## What to inspect

* [System and journal](ARCHITECTURE.md), [study lock](plans/LOCK.md), [frozen prompts](prompts.json), [execution record](EXPERIMENTS.md), [notebook](LOG.md) and [reader code](worker.py).
* [Codec and mathematical controls](analysis/structural/README.md) and [inherited vote interventions](analysis/retrieval/README.md). These are cheap measurements over frozen generations.
* [Source and judgment criteria](data/KEYS.md), [human checks](data/human.md), [per-case 27B](results/large_cases.csv), [per-case 4B](results/small_cases.csv), [consequences of a second read](results/readback_summary.csv), [actual inference](results/compute.csv) and [sensitivity analysis](results/paths_checked.csv).
* [Studies 1–9 and related methods](analysis/PRIOR.md), [reviewer assessment](PAPER-IDEA.md) and [checksums](SHA256SUMS).

For an offline reader open [REPORT.html](REPORT.html) in a browser after downloading. The [interactive comparison](EXPLORER.html) switches readers, measurement criteria and costs. GitHub's file view displays source.

## Review prompt

> Review Study 10 against its original lock. Compare full dialogue with direct restricted retrieval, source plus versions, and dated events on correct content, accepted citations with extras, strict paths and inappropriate edits. Does any improvement survive both readers and the complete cost accounting? Check the separate path audit, paired effects and post-update readbacks before attributing an error to the writer or the reader. Use the tables and original traces to distinguish observed results from hypotheses.

Keep all materials private. The study includes dialogue fragments, source identifiers, reviewer decisions, model inputs and completions.
