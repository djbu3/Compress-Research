# Additional lexical cross-encoder run

See [protocol](CE_PROTOCOL.md), [findings](CE.md), [data setup](README.md), [timestamped commands](logs/commands.tsv) and the parent project's [execution record](../COMMANDS.md). Use a separate copy with empty `ce_transfer` and no `runs/test_ce` traces. The scripts create new files exclusively. Preserve original `runs/test/traces.jsonl` for the exact baseline comparison, `offline/facts.txt` for prior premises and `projection/test.jsonl` for the source offsets.

## Local preparation

```bash
cd /home/seokjoo/locomo_discovery/generalization
mkdir -p ce_transfer
./run.sh ce_prepare ce_prepare.py > logs/ce_prepare.out
./run.sh ce_tests ce_test.py -v > logs/ce_tests.out 2>&1
sha256sum CE_PROTOCOL.md ce_prepare.py ce_policies.py ce_test.py lme.py > logs/ce_freeze.sha256
while ! test -s logs/ce_prepare.time; do sleep 1; done; grep '^exit=0' logs/ce_prepare.time && ./run.sh ce_export ce_policies.py && sha256sum ce_transfer/lme_inputs.jsonl.gz && du -h ce_transfer/lme_inputs.jsonl.gz
```

## Personal GPU

The parent process used this command, replacing the machine login with the `SSH_SPARK` placeholder. The [launcher](../gpu.sh) disables container networking. Only the model script, query strings, required text shortlists and packet-local slots went to Spark. The original model files were already present there.

```bash
cd /home/seokjoo/locomo_discovery
tar cf - -C generalization lme.py -C ce_transfer lme_inputs.jsonl.gz | SSH_SPARK 'cd ~/discovery_1213 && test ! -e src/lme.py && test ! -e lme_inputs.jsonl.gz && test ! -e lme_results.jsonl.gz && tar xf - && mv lme.py src/lme.py && bash gpu.sh lme' > generalization/logs/lme_gpu.out 2>&1 && SSH_SPARK 'cd ~/discovery_1213 && tar cf - lme_results.jsonl.gz' | tar xf - -C generalization/ce_transfer
```

## Local ranking and scoring

```bash
cd /home/seokjoo/locomo_discovery/generalization
gzip -t ce_transfer/lme_results.jsonl.gz && ./run.sh ce_apply ce_apply.py > logs/ce_apply.out && ./run.sh ce_mask ce_audit.py generate > logs/ce_mask.out && ./run.sh ce_score score.py test --suffix _ce > logs/ce_score.out
```

## Masked audit and checks

```bash
./run.sh ce_read1 ce_audit.py read 1 16
./run.sh ce_more ce_stats.py > logs/ce_stats.out
./run.sh ce_read2 ce_audit.py read 17 32
./run.sh ce_read3 ce_audit.py read 33 48
./run.sh ce_read4 ce_audit.py read 49 64
sha256sum ce_transfer/audit/{packet,labels}.txt > logs/ce_manual.sha256
./run.sh ce_audit ce_audit.py score
./run.sh ce_verify ce_diagnostics.py > logs/ce_verify.out
./run.sh ce_tables ce_tables.py
```

The `ce_read` calls displayed all 64 packets. One AI reviewer manually wrote [labels](ce_transfer/audit/labels.txt) before opening method keys and aggregate scores. The redirected score jobs were allowed to run while the reviewer was reading. The two SHA256 inventories [before scoring](logs/ce_freeze.sha256) and [at label freeze](logs/ce_manual.sha256) preserve script and review versions respectively.

The local [candidate builder](ce_prepare.py) stores text for the requested lexical shortlists and their incident neighbors. The [ranker](ce_policies.py) also writes the minimized GPU inputs. [lme.py](lme.py) emits scores and unpadded input lengths in corresponding slots. The final statistics row links the results to input and script SHA256 hashes. Compressed-file timestamps may differ on replay. Keep the original matched gzip pair when reusing existing GPU scores.

[ce_apply.py](ce_apply.py) checks the baseline against the existing no-CE trace for every question. Per-method CPU serialization times in [costs.csv](runs/test_ce/costs.csv) depend on shared prefix cache order and omit neural scoring. Prefer [CE workload counts](runs/test_ce/ce_costs.csv) and the [GPU run log](logs/lme_gpu.out) for neural costs. The [post-run check](logs/ce_verify.out) re-encoded all prefixes for the first two and last two histories and the sole clipped-input history. It also tested structural invariants for the complete trace.

## Exploratory endpoint controls

The [endpoint comparison](ENDPOINTS.md) reuses the existing local CE files. Run these commands from the generalization directory with `runs/endpoints` initially absent. The first scanner records histories where the stored singleton list is insufficient. Recovery is limited to deterministic local reconstruction of missing ranks. The tables require both `summary.csv` and `paired.csv`. The final prefix check reads `traces.jsonl`.

```bash
./run.sh ce_missing ce_missing.py > logs/ce_missing.out
./run.sh ep_recover endpoint_recover.py > logs/ep_recover.out
./run.sh ep_scope -c 'import json,collections; a=[len(set(x["cells"][str(g[0])][1][0] for g in x["pair"])) for x in map(json.loads,open("ce_transfer/candidates.jsonl"))];print(collections.Counter(a),min(a))'
./run.sh ep_apply endpoints.py > logs/ep_apply.out
./run.sh ep_tables endpoint_tables.py > logs/ep_tables.out
./run.sh ep_check endpoint_check.py > logs/ep_check.out
```

### Budget-dependent endpoint control

The later [Half rule](endpoint_half.py) reads the same cached scores, lexical supplement and earlier endpoint traces and creates separate token-only outputs.

```bash
./run.sh ep_half endpoint_half.py > logs/ep_half.out
```
