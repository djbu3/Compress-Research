# Private memory research · Guide for ChatGPT

**Study 10 on this private branch** · [Unified revision-capable memory](unified_memory/README.md) · [Decision](unified_memory/FINDING.md) · [Results](unified_memory/RESULTS.md) · [Tables](unified_memory/analysis/TABLES.md) · [Path audit](unified_memory/analysis/ACQUISITION.md)

Check the difference between exact citations and sufficient evidence. Compare the costs and risks of adding versions, retrieving a short passage and reading the full source.

**Study 9** · [Future-sufficient memory](future_memory/README.md) · [Decision](future_memory/FINDING.md) · [Measurements](future_memory/RESULTS.md) · [Math](future_memory/MATH.md) · [Evidence audit](future_memory/analysis/LANGUAGE.md)

The receiver must find earlier events from their descriptions. Check the distinction between preserving facts, keeping their bindings and having a unique answer. Read the controls before comparing the language-model scores.

**Study 8** · [Uncertainty-aware construction](uncertain_memory/README.md) · [Decision](uncertain_memory/FINDING.md) · [Results](uncertain_memory/RESULTS.md) · [Mathematics](uncertain_memory/MATH.md) · [Audit](uncertain_memory/analysis/LANGUAGE_AUDIT.md)

Study 8 tests what an early record must keep to interpret a later correction. Check the distinction between the artificial reference channel and the small natural validation before generalizing the result.

**Study 7** · [Learning memory structures](learned_structures/README.md) · [Decision](learned_structures/FINDING.md) · [Results](learned_structures/RESULTS.md) · [Natural transfer](learned_structures/research/NATURAL.md)

The learner reused novel relationship keys in a fixed grammar. Changing the language exposed severe extraction errors. See Study 7 for the earlier evidence. The index, inventory and checksums below cover the six preceding studies.

**For study 6 see the [decision](Five_Second_Memory_20261213/five_second_memory/FINDING.md) and [natural-language validation](Five_Second_Memory_20261213/five_second_memory/transfer/RESULTS.md).** The strongest new result concerns evaluation. A system can retrieve more complete evidence by sending both interpretations of a question, even when it cannot distinguish the order of two relationships.

[All reports](REPORTS.md) · [Study inventory](SOURCES.csv) · [File checksums](FILES.sha256)

## Six studies in sequence

| Study | What to look for |
|---|---|
| 1. [LoCoMo compaction](locomo_compaction/RESULTS.md) · [Ablations](locomo_compaction/ABLATIONS.md) | Initial memory writers, hard storage cap, sampled facts and downstream QA. No tested capped writer gave dependable factual recall. |
| 2. [Retrieval-only reassessment](locomo_retrieval/RESULTS.md) · [Review protocol](locomo_retrieval/review_protocol.md) | Separates evidence missing from storage from evidence a retriever missed. The direct patch beat joint greedy at 256 retrieved tokens despite weaker preservation. |
| 3. [Pair retrieval](locomo_discovery/FINDING.md) · [Results](locomo_discovery/RESULTS.md) | Adjacent turns, BM25 and cross-encoder reranking improved LoCoMo retrieval. Check the limits of transfer to LongMemEval-S. |
| 4. [Mathematical investigation](lifelong_math/FINDING.md) · [Derivations](lifelong_math/MATH.md) | Tests whether better selection improves complete evidence delivery. No new selection rule cleared the replacement threshold. |
| 5. [Learning to predict writer loss](writer_loss/FINDING.md) · [Experiments](writer_loss/EXPERIMENTS.md) | Predicting verifier decisions proved a weak guide to which repairs would restore a complete evidence set. |
| 6. [Five-second search](Five_Second_Memory_20261213/five_second_memory/RESULTS.md) · [121 contrasts](Five_Second_Memory_20261213/five_second_memory/LEDGER.csv) | Synthetic graphs, small supervised models, exact optimization, paired order tests, then a separate text-only transfer check. The ledger includes 107 method or ablation comparisons and 14 shared diagnostic probes. |

## How to interpret the latest result

The [mechanism report](Five_Second_Memory_20261213/five_second_memory/MECHANISM.md) defines the cheapest valid witness for each of two questions and the cheapest union covering both. When each question fits separately but the union does not, a retriever returning the same context to both can satisfy at most half of a balanced pair. In 160 mirrored pairs, a policy that sent both predicted paths went from 50% at 80 tokens to 84.86% at 128, averaging histories equally. The [pair-level data](Five_Second_Memory_20261213/five_second_memory/tables/mirror.csv) allow an independent check.

On 960 ordinary synthetic questions the linear path list scored 73.96% at 80 tokens. Ranking by record inclusion mass scored 73.85%, a difference of one question. The [paired comparisons](Five_Second_Memory_20261213/five_second_memory/tables/paired.csv) and [item gains and losses](Five_Second_Memory_20261213/five_second_memory/tables/interventions.csv) show why that is a tie under the [frozen rules](Five_Second_Memory_20261213/five_second_memory/FINAL-LOCK.md). Both systems used a supplied graph executor. Only the text walk went to real corpora, where it failed the transfer criterion.

## Comparisons that need care

- **Storage and delivery use different budgets.** Full support requires one complete acceptable evidence set anywhere in the stored memory. Delivery requires it in a prefix of retrieved records. QA F1, sampled individual facts and complete-evidence rates have different denominators.
- The seven LoCoMo comparison histories are retrospective, with 1,001 positive questions in the retrieval studies. Repeated replays reuse AI-assisted judgments. A human gold audit remains outstanding.
- At 256 retrieved tokens, event and atomic delivery changed from 51.76% and 60.28% with a 96-pair shortlist to 47.28% and 54.59% with a common 32-pair shortlist. Raw storage of 17,907 versus 19,217 tokens reflects different reversible codecs. Check the [replay audit](Five_Second_Memory_20261213/five_second_memory/transfer/RESULTS.md) before comparing writers.
- Synthetic questions use exact typed routes. MuSiQue uses marked paragraphs in question-specific pools. Neither score directly estimates factual retention in free conversation.

## Suggested review prompt

> Read the latest FINDING.md, MECHANISM.md, FINAL-LOCK.md, transfer/RESULTS.md and [prior-work review](Five_Second_Memory_20261213/five_second_memory/research/ORDER_RELATED.md). Act as a skeptical ICML reviewer. Recompute the 80- and 128-token common-context bounds from tables/mirror.csv with equal history weights. Explain why weighting pairs equally changes the answer. Check which comparisons passed the frozen criteria. Separate evidence for an evaluation diagnostic from claims about learned memory construction. Identify the closest precedent, the strongest alternative explanation, and the cheapest independent experiment that could falsify the proposed contribution. Cite repository paths and distinguish measured results from hypotheses. State which files you actually inspected.

For numerical checks, start with Markdown and CSV. The [reproduction guide](Five_Second_Memory_20261213/five_second_memory/COMMANDS.md) explains the compressed traces and execution commands. This archive contains private research data, dialogue, reference answers and review notes. Avoid quoting personal examples when aggregates are sufficient.

## File layout and verification

The six dated releases have been unpacked here so individual reports, scripts and tables can be read directly. Download or clone the repository for binary traces, fitted models and offline HTML readers. The private Git history of the five-second study is in its release directory as a bundle. The five-second folder also includes a subset of prior inputs used during replay. Use the top-level writer_loss and locomo_discovery directories for the full earlier studies.

On Linux or WSL, run `sha256sum --quiet -c FILES.sha256` from the repository root to check every extracted release file. The 37,832 entries exclude the new index, guide, inventory, checksums and Git attributes. The ZIP hashes in SOURCES.csv identify the original local downloads.
