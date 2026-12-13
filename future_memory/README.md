# Future-sufficient memory · Study 9

**Read [FINDING.md](FINDING.md) first.** The receiver has to identify which earlier event a speaker means. This directory contains the private report, complete study inputs, blinded AI reviews, raw model responses, experimental code and numerical results. No reference values or hidden history are available to the memory receiver.

- [Results](RESULTS.md), [experiment record](EXPERIMENTS.md), [decision log](LOG.md), [reproduction](REPRODUCE.md).
- [Mathematics](MATH.md), [closest prior work](lit/REVIEW.md), [restricted competitive analysis](lit/GAP.md).
- [Natural evidence](analysis/LANGUAGE.md), [typed correction audit](analysis/STREAM.md), [source and license](natural/TASKMASTER.md).
- [Exact selection](analysis/witness/README.md), [marginal cost of one extra row](analysis/witness/option/README.md), [ranked codec challenge](checks/CRITIQUE.md).
- [Downloadable offline reader](REPORT.html) with [interactive measurements](EXPLORER.html). Open locally after downloading. GitHub displays source for HTML.
- [Full language traces](results/inference.json.gz) and [follow-up traces](results/replay.json.gz). The per-question tables and all review data are under results and natural. Typed replay traces are in results/eval. Use [SHA256SUMS](SHA256SUMS) to check the files.

For review in ChatGPT, use the private branch research/future-sufficient-20261214. Ask it to compare the same-reader and same-memory controls, distinguish cue ambiguity from compression loss, review the exactness assumptions and inspect the cost of richer codecs. Avoid aggregating text, typed edits and synthetic uniqueness as if they shared a denominator.
