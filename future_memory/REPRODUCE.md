# Reproducing Study 9

Use the future_memory directory on research/future-sufficient-20261214 with its sibling studies present. The portable archive includes the required sibling files. Work in a copy to preserve the original timings. Study 9 has no source dependency on the personal machine except the default interpreter and model locations, both configurable. The original Linux x86-64 environment used Python 3.12.14, NumPy 2.2.6, torch 2.7.1+cpu, transformers 4.53.3 and tokenizers 0.21.4. The system interpreter for the pure Python substudies was Python 3.14.4 with markdown-it-py 3.0.0 for rendering. Set PYTHON_BIN to an equivalent interpreter if needed. The launcher sets offline mode, seed zero for Python hashes and a single CPU math thread. Keep assertions enabled.

## Portable replay without new model calls

Run `bash replay.sh` in an extracted copy for a single replay command. It verifies checksums both before and after the analysis. If ZIP extraction omitted executable permissions, first use `chmod +x run`.

Run the following in the study folder. These were the commands for preparing the locked input and computing results. The AI authoring and audit steps yielded fixed data files. Preserve those files. Missing model output directories are expected, since the complete compressed cache is shipped.

```bash
sha256sum -c SHA256SUMS
./run prepare.py
./run grading.py
./run scoring.py
./run mask.py
./run analysis/language.py
./run second.py
./run replay_score.py
./run mask2.py
./run reliability9.py
./run stream.py dev2
./run stream.py eval
./run analysis/stream_audit.py
./run saturation.py
./run transfer.py
./run statistics9.py
./run checks/test_stream.py
./run checks/verify.py
./run analysis/explorer.py
python3 -B analysis/render.py
```

The stream and packet runners resume automatically from each gzip checkpoint. To regenerate the controlled trials use a **fresh copy** without the generated results/dev2, results/eval, results/collision and results/transfer directories. Make the results parent first. The preliminary dev run used the earlier ordering in 5bc05b6, kept in results/dev for provenance. Use dev2 for the canonical implementation. The independent ranked comparator and action checks actually rerun simulations.

```bash
./run stream.py dev2 > logs/dev2.txt
./run stream.py eval > logs/eval.txt
./run saturation.py | tee logs/collision.txt
./run transfer.py | tee logs/transfer.txt
./run checks/ranked.py | tee logs/ranked.txt
./run statistics9.py > logs/stats.txt
./run checks/actions.py | tee logs/actions.txt
./run analysis/stream_audit.py
(cd lit && python3 -B check_gap.py | diff -u gap_checks.txt -)
(cd analysis/witness && python3 -B study.py | tee runtime.txt && python3 -B codec.py | tee codec_runtime.txt && python3 -B -m unittest -v test_witness && python3 -B tabulate_results.py | tee TABLES.md)
(cd analysis/witness/option && python3 -B experiment.py | tee runtime.txt && python3 -B check.py | tee check.txt && python3 -B tables.py | tee TABLES.md)
```

The original [witness](analysis/witness/README.md) and [option](analysis/witness/option/README.md) protocols give the individual commands. Recomputing timing columns changes the file hashes. The [Taskmaster provenance](natural/TASKMASTER.md) explains how to recheck the source excerpts against the pinned public release. Reproduction does not require downloading the full corpus.

## Optional original compute paths

To reproduce the frozen embedding intervention, set MINILM to a local copy of all-MiniLM-L6-v2 with matching hashes from [the run log](logs/forecast.txt). No fine-tuning is used.

```bash
./run forecast.py > logs/forecast.txt 2>&1
./run analysis/language.py
```

The [original model manifest](../locomo_discovery/frozen/assets/model_manifest.json) identifies Qwen/Qwen3-4B-Instruct-2507-FP8 at revision 8591804019c8b22094c3b5b4454e0edc05dffc98. Both worker logs start with matching SHA-256 values for tokenizer and weights. The DGX Spark GB10 used local Docker tag vllm/vllm-openai:qwen38 with vLLM 0.1.dev19754+g3a0914114, torch 2.13.0+cu130, no container networking, read-only cached weights, 4,096 context, 48 concurrent items, 8,192 batched tokens, 6 GiB KV cache, greedy temperature 0, seed 17. Maximum output 640 tokens per write, 36 per antecedent. Batch order and system prompts are in inference.py, inference2.py, prompts.json and prompts2.json. Greedy GPU decoding can vary between installations.

With the private SSH destination in SPARK and an already configured equivalent host, the exact launch sequence is below. A new run requires a fresh remote work directory named future9_1214. Existing runs can resume using resume in place of start. Launch scripts never send gold targets, reviews or outcome tables. Inference traces include the full actual prompt, SHA, text, counts, finish reason, cached prefix length, batch statistics and generated token log probabilities. Log probabilities are diagnostics only. The second run reads the original writer cache on the host. To isolate a new run, save review-linked original outputs separately. A fresh generation may produce new strings requiring a new masked review.

```bash
./run prepare.py
bash launch.sh start > logs/spark.txt 2>&1
bash launch.sh get
./run scoring.py | tee logs/scoring.txt
./run second.py
bash launch2.sh start > logs/replay.txt 2>&1
bash launch2.sh get
./run replay_score.py | tee logs/replay_score.txt
./run reliability9.py | tee logs/reliability.txt
```

Do not silently apply old code-number judgments to newly generated prompts or changed predictions. Compare masks by item and string and regenerate any changed judgments independently. The portable replay above checks deterministic scoring against the recorded cache and existing labels. Audit assignments used separate AI agents. The two local inference runs used no external model endpoint. The review scripts check mask digests before applying stored code-number judgments.
