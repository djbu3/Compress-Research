# LongMemEval-S admission controls, private experiment

Start with [the report](REPORT.md) and [tables](TABLES.md). The writer and retriever generate no questions or answers. This folder contains private annotations, model-reader cards and case-level measurements. Keep it out of public source control.

## Replay

In the private experiment copy, use Linux, one hardware thread, Python 3.12.14, NumPy 2.5.5, tokenizers 0.22.2, GNU time and taskset. The local defaults below match the experiment. The script checks the source file and tokenizer SHA-256 from [projection.py](frozen/projection.py). The 277,383,467-byte source and Qwen tokenizer are external prerequisites. The frozen directory contains copies of the original projection and evaluation subset from the prior generalization experiment. No original archive files were edited.

```bash
cd "$HOME/lifelong_math/transfer"
export PYTHON="$HOME/locomo_compaction/.venv/bin/python"
export LONGMEMEVAL_SOURCE="$HOME/MEMORY_RESEARCH/.local/sources/longmemeval-s/longmemeval_s_cleaned.json"
export TOKENIZER_PATH="$HOME/locomo_retrieval/assets/tokenizer.json"
export CORE=3
sha256sum -c logs/core.sha256
bash replay.sh
sha256sum -c logs/csv.sha256
```

The first replay resumes each history from completed files and rebuilds the reports using saved timings. It reuses the 112-state direct replay if present. A fresh rerun can be performed in a new directory without the runs directory, using the scripts, frozen, audit, lock documents and logs containing the SHA-256 manifests. Running `bash replay.sh all` in the copy forces direct replay. Fresh timings and their report columns will vary. The bundled labels are applicable only to byte-identical cards, which the script checks on regeneration. No new semantic assessment is part of replay. For quick checks without reranking histories use these commands.

```bash
export LME_CACHE="$PWD/frozen"
bash run.sh smoke test_transfer.py -v
bash run.sh smoke_dp pointwise_score.py --test
```

[Exact executed commands](logs/commands.tsv) list the GNU time wrapper and arguments from this run. All commands were issued in the transfer directory. The initial jobs read from `$HOME/locomo_discovery/generalization` and the final cached replay used the frozen subset copied here. The first extra run used `LME_CACHE="$PWD/frozen"`. A reference invocation for the cached replay was

```bash
bash replay.sh > logs/replay.log 2>&1 && sha256sum -c logs/csv.sha256 > logs/replay_check.log
```

The wrapper records wall, user CPU, system CPU, peak KiB RSS, exit code and file I/O per command under logs. Jobs sharing CPU 3 may overlap in elapsed time. Peak RSS is per process. Warm timings exclude preprocessing, direct byte replay separates writer, index opening and query measurements. The assistant reader's manual model judgments are separate from the numerical runner. Its inference cost and token counts are unavailable. No API, training, neural retriever or generative calls occurred in the runner.

## Storage contract

A record is the exact date string, a space, the role, a vertical bar, a space, the original message and a newline. Each record is prefixed by its decimal UTF-8 payload byte length and a colon. Continuation records of a session in session FIFO use a semicolon instead of that colon, allowing the next update to reconstruct full eviction units. These private-state delimiters and every date and role are charged. Tokenizer costs are additive here because newlines separate digit-prefixed records, digits tokenize individually and one delimiter precedes the numeric date. The code checks whole serializations on a deterministic sample, round-trips every full payload, and compares to direct decoding on the 112-state replay. Delivery uses the record itself, without its private length frame. No original case or source IDs, order vectors, discarded text, term counts, ranking keys or dense indexes persist in deployment state. Random draws come from an exogenous stream. Replay seeds and counters are simulation bookkeeping.

The admission source exposes whole sessions in chronological order. Each randomized policy appends selected complete messages. The session policy shares its first coin, consecutive pairs share their first coin, and the matched shuffled pairs permute within the just-arrived session. Each FIFO discards oversized units on arrival and evicts oldest retained units to make room. Ranking uses ASCII alphanumeric lowercase terms, unique query terms, BM25 k1=1.5 and b=.75 with positive log1p IDF. The query is the original benchmark string only. Retrieval stops at the first nonfitting message and cannot resume after it. Equal scores preserve arrival order. All official target and marked positions are evaluation-only.

## Files and diagnostics

* [LOCK.md](LOCK.md), [VARIANCE-LOCK.md](VARIANCE-LOCK.md), [CROSSOVER-LOCK.md](CROSSOVER-LOCK.md), [POINTWISE-LOCK.md](POINTWISE-LOCK.md) and [POINTWISE-ALIGN.md](POINTWISE-ALIGN.md) state the initial and sequential exploratory predictions. Their checksums are local integrity checks, without external timestamps.
* stream.py prepares message-local costs. admission.py implements append and FIFO. rank.py simulates retention and recomputes corpus statistics after selection. live.py independently executes the byte-only writer. analytic.py evaluates annotation support probabilities and the global hypergeometric control. bounds.py computes strict feasibility and cost variation. score.py records complete, session and partial proxies at every cut.
* precision.py, mixed.py and pointwise.py write rankings with no access to labels. Their corresponding score scripts inspect positions only afterward. audit.py generates the second-reader packets and joins recorded grades. report.py and extra.py regenerate the tables, positive-history frontier and abstention diagnostics.
* The seed grid is 3721 through 3728. Policy coupling uses the current case index to select a repeatable random stream. The precision check starts at 980213 and the mixed experiment at 93731. Neither reader identity nor marks affect draws. Bootstrap seed is 3721. The source split is in frozen/projection with case indices and byte spans. Offline evaluation labels are confined to frozen/offline.
* runs/shape contains record-level costs, runs/order the original-to-clock date order, and runs/ranked the initial prefix rankings, actual costs, counts and full cap traces. Each result contains record count, stored tokens, bytes, ordered positions, nine prefix lengths, nine delivered token costs and warm ranking nanoseconds. Each cap trace contains per-session total cost and retained indices. Position keys are strictly for simulation or evaluation. runs/test_seed.jsonl.gz has rows with case, policy key and ten metric arrays. Their order is full, five k cuts, then four token cuts. Each array reports all marks, all target sessions, fraction of marks, both conjunctions, absent in storage and stored but missed. runs/test_acquisition.csv lists first availability, later losses and final survival. The columns of all CSVs are named.
* runs/antithetic and runs/mixed contain compressed rank matrices and budget cutoffs. runs/pointwise and runs/fixed are offline pointwise orders. Summary and case files have corresponding names, with replicated referring to antithetic tapes. The mixed data encode complement using the sign of rank. runs/envelope.csv gives ideal delivery ceilings, and runs/var.csv conditional storage variances. [Audit notes](audit/notes.md) discuss limitations.
* Corrected failures remain in logs. An empty pre-clock history broke initial concatenation, a duplicated column name stopped the pilot aggregation, and a missing unit test import broke the first test run. A second pointwise worker initially collided on a temporary filename. Its first worker finished, temporary paths now include process IDs, and the rerun completed. The final replay executes stages sequentially. The second ranker was appended after the first worker launched, before outcome analysis. The final scripts implement both.

## Resource and replay audit

The 26 first-pass instrumented jobs used 770.45 CPU seconds in total, including all four failed invocations. The 19-job sequential cache replay added 108.83 CPU seconds and 137.94 seconds of summed elapsed command time. The 45 runs summed to 879.28 CPU seconds and 1,432.00 seconds of elapsed command time, with a per-process maximum of 179,044 KiB RSS. The elapsed sum includes overlap. The numerical experiment stayed below its 2,100 CPU-second budget. The eight unit tests and 40 exhaustive four-partition comparisons passed. All 39 CSV checksums matched after cached replay, as recorded in [replay_check.log](logs/replay_check.log). Fresh direct timings and a rerun from original corpus bytes are separate checks. The latter was performed on the 112-state subset during the initial study.
