# LongMemEval-S transfer experiment

See the [additional exploratory cross-encoder experiment](CE.md) for the GPU transfer check, controls and [separate replay commands](CE_REPLAY.md).

Start with [results and limitations](REPORT.md) and the [pre-evaluation protocol](PROTOCOL.md). This study compares retrieval from the **entire available raw history**. The cap limits the returned text. It leaves the full index and source history in storage. A successful query is therefore different from retaining information in a bounded persistent memory. No answers are generated or judged.

## Reproduction

Use Linux, Python 3.12 and Hugging Face tokenizers 0.22.2. The [benchmark authors](https://github.com/xiaowu0162/LongMemEval#data-format) document the [cleaned release](https://huggingface.co/datasets/xiaowu0162/longmemeval-cleaned/blob/main/longmemeval_s_cleaned.json) used here. Supply the local immutable data and Qwen tokenizer through the paths below. The SHA256 constants in [projection.py](projection.py) reject a different version of either input. Files are read locally without model downloads or inference. The original machine used CPU 3. Choose an allowed CPU number on other machines. The wrapper sets one shared CPU affinity, single-threaded tokenizer and library settings, and a 960 MiB virtual address-space limit.

For a fresh run, work in an isolated copy of this directory with empty `runs` and `logs` directories. Preserve the source scripts and the manually written `offline/facts.txt`. To reproduce the audit, retain `audit/labels.txt` and `audit/packet.txt` as well. The retrieval script skips existing complete case-policy rows when reusing a directory. Score commands rebuild aggregate CSV files. A separate `--suffix` can be supplied to both `experiment.py` and `score.py` for an independent trace folder.

```bash
cd /home/seokjoo/locomo_discovery/generalization
export LONGMEMEVAL_SOURCE="$HOME/MEMORY_RESEARCH/.local/sources/longmemeval-s/longmemeval_s_cleaned.json"
export TOKENIZER_PATH="$HOME/locomo_retrieval/assets/tokenizer.json"
export PYTHON="$HOME/locomo_compaction/.venv/bin/python"
export CORE=3
./run.sh prepare prepare.py
./run.sh schema schema.py
./run.sh tests_frozen test_generalization.py -v
./run.sh pilot_frozen experiment.py dev --suffix _frozen
./run.sh scorepilot_frozen score.py dev --suffix _frozen
./run.sh test_all experiment.py test
./run.sh scoretest score.py test
./run.sh verify verify.py
./run.sh compare compare.py
./run.sh packet semantic.py generate
./run.sh semantic semantic.py score
```

The [execution log](logs/commands.tsv) contains the actual invocations with UTC timestamps. Each `logs/<label>.time` contains exit status, elapsed seconds, CPU time, maximum RSS in KiB and I/O block counts. The first four-method pilot used the code in [pilot_snapshot](pilot_snapshot/). To replay it in a clean copy, place the four archived files in the copy's root alongside the shared scripts, run the initial tests, pilot and scoring commands shown in the log, then restore the six-method versions before the frozen run. Frozen SHA256 inventories are [the original pilot](logs/pilot_freeze.sha256) and [the held-out experiment](logs/test_freeze.sha256). Recheck them from this folder with

```bash
sha256sum -c logs/test_freeze.sha256
sed -E 's@ (PROTOCOL.md|experiment.py|retriever.py|test_generalization.py)$@ pilot_snapshot/\1@' logs/pilot_freeze.sha256 | sha256sum -c -
```

## Interfaces and audit trail

| File | Function |
|---|---|
| [prepare.py](prepare.py) and [projection.py](projection.py) | Stream the original JSON array, pin UTF-8 offsets and compute the split. A source row is decoded in memory and projected to dated role/content pairs and a question before retrieval. The excluded label fields exist in the upstream file. This is a software boundary, with a unit test for changing labels. |
| [projection/manifest.json](projection/manifest.json) | Counts, split strata and schema diagnostics across all 500 source histories. Each file of offsets contains only case number, starting byte and length. |
| [offline](offline/) | Scoring-only positional labels, IDs, split hashes, dates and categories. No textual benchmark answers. The preselected semantic sample and hand-authored premises are kept here. |
| [retriever.py](retriever.py) | Exact candidate representation, BM25, pairing, score updates and cap rules. The ranker sees the question string only after indexes exist. |
| [experiment.py](experiment.py) | Writes trace rows. Each `points` entry is record count and exact Qwen token count. `ranked` stores the prefix through the largest cutoff plus one extra position when available. `loc` stores zero-based session, message, part and total part count in that order. `t256_sha` hashes the exact returned UTF-8 text. |
| [score.py](score.py) and [compare.py](compare.py) | Compute the frozen grid and paired intervals versus BM25, then secondary differences between controls and across chunking policies. Additional comparisons are descriptive. |
| [test_generalization.py](test_generalization.py) and [verify.py](verify.py) | Exercise the projection, tokenization, scoring, tie, expansion and boundary rules. Audit all stored positions and cap counts structurally, then re-encode fixed samples and check overflow of the next record. |
| [semantic.py](semantic.py) | Reconstruct the whole-message 256-token returned texts, check their SHA256 values, merge identical payloads for a given case and mask method identities by deterministic ordering. Manual labels in [audit/labels.txt](audit/labels.txt) are fixed inputs to the audit scorer. |
| [runs/test](runs/test/) | `summary.csv` has all 108 method-policy-budget cells. `per_query.csv` retains eligible query outcomes. `age.csv` is target-level. `strata.csv` is question-level. `paired.csv` and `secondary_pairs.csv` include win/loss counts. `costs.csv` includes all queried histories. |

The full source remains external. The audit packet contains short verbatim snippets from benchmark inputs. Treat it as local research material. Rank traces are positions and hashes, so original text outside the packet must be reconstructed from the pinned release.

## Chronology and captured commands

The [machine-readable command list](logs/commands.tsv) captures the actual argument vectors for preparation, diagnostics, both pilots, tests, held-out retrieval, scoring, validation and packet inspection. The following freeze and shell output operations accompanied the recorded Python calls. A human-readable record of the launch order and redirects is included to make replay possible.

```bash
cd /home/seokjoo/locomo_discovery/generalization
./run.sh prepare prepare.py
./run.sh schema schema.py
./run.sh inspect inspect_cases.py --limit 520
./run.sh inspect2 inspect_cases.py 262 155 --limit 5000
./run.sh inspect3 inspect_cases.py 274 413 --limit 340 --context 10
./run.sh test test_generalization.py -v
sha256sum PROTOCOL.md projection.py prepare.py experiment.py retriever.py test_generalization.py offline/facts.txt > logs/pilot_freeze.sha256
./run.sh pilot experiment.py dev
./run.sh scorepilot score.py dev
mkdir -p pilot_snapshot
cp retriever.py experiment.py test_generalization.py PROTOCOL.md pilot_snapshot/
./run.sh tests_frozen test_generalization.py -v && sha256sum PROTOCOL.md projection.py prepare.py experiment.py retriever.py test_generalization.py score.py offline/facts.txt offline/sample.json projection/dev.jsonl projection/test.jsonl > logs/test_freeze.sha256 && ./run.sh pilot_frozen experiment.py dev --suffix _frozen && ./run.sh scorepilot_frozen score.py dev --suffix _frozen && ./run.sh test_all experiment.py test > logs/test_all.out && ./run.sh scoretest score.py test > logs/scoretest.out
```

After the frozen six-method run, `./run.sh tables report_tables.py` generates [TABLES.md](TABLES.md) from the original CSV outputs and supplementary paired differences. The labels in `audit/labels.txt` were written directly by a single AI reviewer. Replaying `semantic.py score` evaluates those same labels. Recreating an independent human review requires new masked annotations.

The [source notes](SOURCES.md) explain timestamp irregularities and the audit's scope. The supplementary comparison, audit, table and post-run validation scripts were hashed while the retrieval job was running, before opening held-out scores.

```bash
sha256sum semantic.py compare.py report_tables.py verify.py > logs/supplement.sha256
```

After retrieval I ran the following audit and validation sequence. The four reads show the entire method-masked packet. Each set of labels was written before the next was read. The diagnostic cross-tabulation and the case 483 source check followed the label freeze.

```bash
./run.sh packet semantic.py generate && ./run.sh read1 semantic.py read 1 15
./run.sh read2 semantic.py read 16 30
./run.sh read3 semantic.py read 31 45
./run.sh read4 semantic.py read 46 65
sha256sum audit/packet.txt audit/labels.txt > logs/manual.sha256
./run.sh semantic semantic.py score && cat logs/scoretest.out && cat logs/test_all.time logs/scoretest.time && ./run.sh verify verify.py > logs/verify.out && ./run.sh compare compare.py && ./run.sh tables report_tables.py && ./run.sh schema_check schema.py > logs/schema.out
./run.sh diagnostic diagnostics.py > logs/diagnostic.out
./run.sh caveat inspect_cases.py 483 --limit 600
./run.sh tests_final test_generalization.py -v > logs/tests_final.out 2>&1
```
