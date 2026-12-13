# What should a long-term memory keep together?

**Open [REPORT.html](REPORT.html) first.** The [interactive explorer](FRONTIER.html) works offline. [Findings](FINDING.md) · [All measured tables](RESULTS.md) · [Literature](LITERATURE.md) · [Idea register](IDEAS.md) · [Baselines](BASELINES.md) · [Protocol](EXPERIMENTS.md) · [Failure cases](CASES.md) · [Run log](LOG.md) · [Scale plan](SCALE-PLAN.md) · [Commands](COMMANDS.md).

For short conversational turns, the practical choice here is a lossless archive and BM25 over adjacent pairs with cross-encoder reranking. It preserved 99.54% of complete evidence sets and supplied 63.08% in a 256-token context. Opening the same amount of surrounding text can hurt retrieval in long messages. The strongest capped event writer retained just 14.99% at 1,000 stored tokens under the preselected admission policy. The [LongMemEval-S transfer](generalization/CE.md) is a separate proxy task.

This is a private research package. It includes LoCoMo dialogue, references, evidence decisions, experimental writer traces and derived LongMemEval-S records. Treat it as local material. See [LoCoMo license](frozen/assets/LICENSE.txt), [source manifest](frozen/assets/data_manifest.json) and [transfer sources](generalization/SOURCES.md). Prior projects and the public branch are unchanged.

## Replay without downloading models

Use a fresh extracted copy on Linux or WSL. Preserve the original for audit. All paths are relative to the experiment directory. Hash validation precedes rewriting any generated table. The scientific Python stack uses CPython 3.12. The HTML builder also uses markdown-it-py.

~~~bash
sha256sum -c --quiet archive.sha256
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
export PYTHON_BIN="$PWD/.venv/bin/python"
chmod +x run replay.sh
./replay.sh
./run src/serve.py query deployment/42/switch.z 'What games did they play?' --budget 256
~~~

This validates the locks, recomputes the comparisons, mechanism, intervals, audit and casebook from cached results, and runs integrity checks. To rebuild all local search orderings and per-question verdicts from stored passages, reviewed witness sets and cached neural scores use the longer mode below. Timing fields and gzip headers can change. The two original projects are needed only for source re-projection and the older candidate diagnostics.

~~~bash
./replay.sh all
python3 research/explorer.py
./run research/render.py
~~~

The sample CLI uses pair BM25 alone. To run the tested CE32 recipe, use the pinned model directory named ce in a compatible CUDA environment with torch and transformers. The three CPU requirements alone do not supply CUDA. The Spark execution used the image identified in [the manifest](frozen/assets/model_manifest.json). The executable expects two speakers and normalized date strings like the supplied data. It appends one source-session JSON object at a time. Each append to an existing path is real, so use a fresh output for this example.

~~~bash
./run -c "from common import read,emit; emit('session_example.json',read('sources/conv-42.json')[0])"
./run src/serve.py append example.z session_example.json
./run src/serve.py query deployment/42/switch.z 'What games did they play?' --ce ce --budget 256
~~~

## Rebuild chronological state from cached writer outputs

In a separate working copy, run the following before the longer replay. Exact text and record order must match the stored cache. Do not reuse an evidence judgment after changing the writer output. The validation script rejects mismatched prompts, panels and records in their corresponding stages.

~~~bash
./run src/memory.py pilot
./run src/memory.py dev
./run src/memory.py test
./run src/store.py 41,26,30 raw,event,atom 0 all
./run src/store.py pilot raw 1000 fifo,detail,diverse
./run src/store.py dev raw,event,atom 1000,1500,3000,6000 fifo,old,random,detail,density,diverse,rare
./run src/store.py test raw,event,atom 0,1000,1500,3000,6000 fifo,old,random,detail,density,diverse
./run src/codec.py test
./run src/packet.py check 41,26,30,42,43,44,47,48,49,50
~~~

For full neural regeneration see [commands](COMMANDS.md), [GPU launcher](gpu.sh), [constructor](src/writer.py) and [search](src/neural.py). The development machine already held the Qwen checkpoint. Download scripts pin the smaller models. Model weights and SSH configuration are excluded from this package. The LongMemEval-S raw release is not bundled. Its [rebuild instructions](generalization/README.md) and [model commands](generalization/CE_REPLAY.md) use separate dependencies and the verified source. This study did not generate QA answers.
