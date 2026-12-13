# Efficient lifelong memory · 13 December 2026

Start with [the report](REPORT.html), [interactive explorer](EXPLORER.html) or [one-page decision](FINDING.md). The central result concerns when joint retention increases complete support but reduces short-context delivery. No new selector passed the replacement rule. All work here is retrieval-only.

**Private research material.** The package contains conversation-derived text, benchmark reference material, query strings, adjudications and private execution logs. Keep the entire tree out of public version control. See [LoCoMo release conditions](inputs/frozen/assets/LICENSE.txt). Original datasets for the external transfer tests remain separate. The public project and earlier studies are unchanged.

## Read or reproduce

The HTML works offline. When opening a separate copy, the study chapters and interactive figure are embedded. For local file links, extract the ZIP and open REPORT.html in the extracted directory. The most useful tables are [all deployment conditions](tables/matched_frontiers.csv), [lifetime traces](tables/lifetime.csv), [per-question reranking](tables/ce_queries.csv), [Boolean survival](tables/test/paths.csv) and [review cards](review/42.txt). Use the links below for experiment-specific instructions.

On Linux or WSL use a freshly extracted copy. The cached replay verifies inputs before writing derived tables. It needs neither network nor accelerator once dependencies are installed. Use a separate virtual environment so its files stay outside the experiment. Windows extraction may lose Unix execute permissions.

~~~bash
cd lifelong_math
chmod +x run replay.sh measure
python3.12 -m venv ../memory_math_env
../memory_math_env/bin/python -m pip install -r requirements.txt
export PYTHON_BIN="$(realpath ../memory_math_env/bin/python)"
./replay.sh check
./replay.sh cached
~~~

The local runtime used CPython 3.12 with NumPy 2.2.6 and tokenizers 0.21.4. The script defaults to the bundled inputs and supports DISCOVERY pointing to the complete earlier private archive. Set PYTHON_BIN when the original local environment is absent. The check mode verifies every packaged file and runs core tests. Cached mode adds prior regrading, reconstruction from per-history checkpoints and 21 table checksum assertions. Fresh gzip timestamps can change file digests. Run each mode on a fresh extraction. The optional extended mode also computes exact probability curves and geometry with frozen keys. Fresh wall times and heterogeneous CPUs can produce minor numerical differences. Preserve failed logs and first diagnose version drift.

* [Full command history](COMMANDS.md) and [execution design](EXPERIMENTS.md)
* [Protocol](PROTOCOL.md), [testbeds](TESTBED.md), [baselines](BASELINES.md), [hypotheses](IDEAS.md), [prior work](LITERATURE.md), [derivations](MATH.md)
* [Results](RESULTS.md), [mechanism](MECHANISM.md), [timeline](LOG.md), [scale plan](SCALE-PLAN.md), [paper outline](PAPER-OUTLINE.md)
* [Synthetic testbed](synthetic/README.md), [pruning proof](synthetic/CERTIFICATE.md), [LongMemEval-S reproduction](transfer/README.md), [additional ordering](transfer/extra_order/REPORT.md), [slot and predictor screens](screens/README.md)

The inputs folder is a minimal verified projection for the current code. Historical scripts inside it can reference other files from the old 492 MiB discovery ZIP. The complete predecessors are separate. The bundled precomputed GPU jobs and checkpoints are private experimental data. They are never usable deployment state.
