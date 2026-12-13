# Commands executed during the investigation

These are the recorded research and transfer commands in launch order from the experiment directory. Runs overlapped. SSH_SPARK represents the private noninteractive SSH invocation to the user's personal Spark. No credentials or hostnames are distributed. This is an audit trail, not a script to rerun verbatim on existing outputs. File creation, intermediate inspections and editorial changes are omitted. For a clean local replay use [README.md](README.md).

* The first pilot used the initial source preserved as src/writer_v1.py. At that stage the program was named src/writer.py. Its hash is in assets/pilot.sha256. The revised prompt is checked in assets/writer-lock.sha256. The first attempt to extract the MiniLM download helper needed a closing brace. The final scripts and weight hashes are included.
* The two-pass retrieval script filled missing cross-encoder scores without altering the original shortlist. The local within-date ordering in the late-interaction control was corrected on development before running that component on the comparison set. A staging copy of prior archives was added toward the end for replay. The source and reference snapshots had already been loaded from those archives.
* Some compound commands conclude with a status probe. The last two file lookups for the separate Astra companion failed after the input snapshots had copied and both lock checks passed. The handoff includes the instructions inline. For an independent check compare the previous [public study](https://github.com/djbu3/Compress/tree/bdae20aafa203849c74c39ce28a6eec446eb8a5f/experiments/2026-12-13_locomo_retrieval).
* See [pool commands](research/POOLS.md), [transfer shell log](generalization/logs/commands.tsv), [CE replay](generalization/CE_REPLAY.md), [test commands](tests/REVIEW.md) and [explorer validation](tests/explorer.md). Reader assignments were qualitative. Individual review notes and frozen decision files accompany each packet. No numeric claims rely on this log alone.

~~~bash
# 1
SSH_SPARK 'date -u; nvidia-smi --query-gpu=name,memory.free,utilization.gpu --format=csv; free -h; df -h ~|tail -1; docker ps --format "{{.Names}} {{.Status}}"|head -16; ls -d ~/*locomo*; ls -d ~/.cache/huggingface/hub/models--* | sed "s|.*/||" |head -30; ls ~/retrieval_1213|head -20'

# 2
SSH_SPARK 'mkdir -p ~/discovery_1213; cd ~/discovery_1213; for m in cross-encoder/ms-marco-MiniLM-L6-v2 BAAI/bge-reranker-base intfloat/e5-small-v2; do curl -fsSL --retry 2 "https://huggingface.co/api/models/$m" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d[\"id\"],d[\"sha\"],[r[\"rfilename\"] for r in d[\"siblings\"] if \"/\" not in r[\"rfilename\"]])"; done; ls ~/locomo_1213|head -38; ls ~/locomo_1213/model|head -8'

# 3
SSH_SPARK 'bash -s' < model_download.sh > assets/models.sha256

# 4
python3 src/sources.py && sha256sum PROTOCOL.md src/writer.py sources/* > assets/pilot.sha256

# 5
tar cf - gpu.sh src/writer.py sources/conv-41.json | SSH_SPARK 'cd ~/discovery_1213 && tar xf - && bash gpu.sh writer event:41 atom:41' > logs/writer_pilot.log 2>&1

# 6
cat assets/models.sha256 |cut -c65- |tail -3; tail -3 logs/writer_pilot.log |cut -c1-165; cat ../locomo_retrieval/tables/storage.csv |head -2; date -u; du -sh generalization; cat ../locomo_retrieval/auto_pilot.log

# 7
./run src/memory.py pilot | tee logs/smoke.log

# 8
mkdir -p external && for repo in JiayuHuang01/ContextFact emorynlp/DyCP thomasfevre/agent-memory-bench; do git clone --quiet --depth=1 --filter=blob:none --no-checkout https://github.com/$repo.git external/${repo#*/} && git -C external/${repo#*/} rev-parse HEAD; done | tee assets/upstream-revs.log

# 9
mkdir -p assets/upstream; git -C external/DyCP show HEAD:dycp.py > assets/upstream/dycp.py && git -C external/agent-memory-bench show HEAD:src/locomo_hybrid_fusion.py > assets/upstream/fusion.py && git -C external/agent-memory-bench show HEAD:src/locomo_granularity.py > assets/upstream/granularity.py && git -C external/ContextFact show HEAD:contextfact/retrieval/search.py > assets/upstream/contextfact.py

# 10
SSH_SPARK 'cd ~/discovery_1213 && tar czf - writers/event/conv-41 writers/atom/conv-41' | tar xzf -

# 11
tar cf - gpu.sh src/writer.py sources | SSH_SPARK 'cd ~/discovery_1213 && tar xf - && bash gpu.sh writer event:41 atom:41 event:26,30 atom:26,30' > logs/writer_dev.log 2>&1

# 12
./run src/store.py pilot raw 0,1000 fifo,detail,diverse && ./run src/memory.py dev

# 13
head -n 11 model_download.sh | sed '/^getfiles ce/d' > mini_download.sh; echo 'getfiles mini sentence-transformers/all-MiniLM-L6-v2 1110a243fdf4706b3f48f1d95db1a4f5529b4d41' >> mini_download.sh; cat mini_download.sh; SSH_SPARK 'bash -s' < mini_download.sh > assets/mini.sha256

# 14
sed -i '12i }' mini_download.sh; bash -n mini_download.sh && SSH_SPARK 'bash -s' < mini_download.sh > assets/mini.sha256

# 15
./run src/spans.py pilot pilot raw,B1_F,JS_F,B1_B,C2_F && tail -4 logs/writer_dev.log |cut -c1-130; date -u

# 16
tar cf - src/neural.py src/common.py src/spans.py gpu.sh jobs/pilot assets/models.sha256 assets/mini.sha256 | SSH_SPARK 'cd ~/discovery_1213 && tar xf - && sha256sum -c --quiet assets/mini.sha256 assets/models.sha256 && bash gpu.sh neural pilot mini,e5,ce raw,B1_F,JS_F' > logs/neural_pilot.log 2>&1

# 17
SSH_SPARK 'cd ~/discovery_1213 && tar cf - emb/pilot' | tar xf -

# 18
SSH_SPARK 'cd ~/discovery_1213 && tar czf - writers2/event/conv-41 writers2/atom/conv-41 writers2/event/conv-26 writers2/atom/conv-26 writers2/event/conv-30 writers2/atom/conv-30' | tar xzf -

# 19
./run src/store.py 41,26,30 raw,event,atom 0 all && ./run src/packet.py prep 41,26,30 event,atom && ./run - <<'PY'
from memory import *
for h in ['41','26','30']:
 for a in ['event','atom']:
  print(h,a,collections.Counter(w['reason'] for k,v,w in stream(h,a)))
PY
head -3 panels/41/A.txt; head -3 panels/41/B.txt; date -u

# 20
./run src/spans.py dev dev raw,B1_F,JG_F,event_all,atom_all,B1p_B,B1_B,JG_B,JS_F,JS_B,B1s_B

# 21
tar cf - src/neural.py src/common.py src/spans.py gpu.sh jobs/dev assets/models.sha256 assets/mini.sha256 | SSH_SPARK 'cd ~/discovery_1213 && tar xf - && sha256sum -c --quiet assets/mini.sha256 assets/models.sha256 && bash gpu.sh neural dev mini,e5,ce raw,B1_F,JG_F,event_all,atom_all' > logs/neural_dev.log 2>&1

# 22
SSH_SPARK 'cd ~/discovery_1213 && tar cf - emb/dev' | tar xf -

# 23
./run src/store.py dev raw,event,atom 1000,1500,3000,6000 fifo,old,random,detail,density,diverse,rare > logs/caps_dev.log

# 24
sha256sum WRITER-LOCK.md src/{writer,store,memory}.py sources/* > assets/writer-lock.sha256; ./run src/memory.py test > logs/load_test.log

# 25
tar cf - gpu.sh src/writer.py sources | SSH_SPARK 'cd ~/discovery_1213 && tar xf - && bash gpu.sh writer event:42,43,44,47,48,49,50 atom:42,43,44,47,48,49,50' > logs/writer_test.log 2>&1

# 26
./run src/compare.py pilot pilot main && ./run src/compare.py pilot pilot extra && ./run src/compare.py dev dev main > logs/main_dev.log && ./run src/compare.py dev dev caps > logs/rankcaps_dev.log

# 27
sha256sum LOCK.md src/{judge,policies,compare,spans,neural}.py tables/{main,caps}_dev/summary.csv > assets/comparison-lock.sha256

# 28
./run src/store.py test raw 0,1000,1500,3000,6000 fifo,old,random,detail,density,diverse > logs/caps_test_raw.log

# 29
tar cf - src gpu.sh | SSH_SPARK 'cd ~/discovery_1213 && tar xf - && bash gpu.sh extend dev raw,B1_F,JG_F,event_all,atom_all' > logs/extend_dev.log 2>&1

# 30
SSH_SPARK 'cd ~/discovery_1213 && tar cf - emb/dev' | tar xf -

# 31
./run src/matched.py dev dev > logs/match_dev.log

# 32
sed -i "s/-order(order(mix))/-order(mix).argsort(axis=1)/" src/matched.py; ./run src/matched.py dev dev > logs/match_dev.log

# 33
SSH_SPARK 'cd ~/discovery_1213 && tar czf - writers2/event/conv-42 writers2/atom/conv-42 writers2/event/conv-43 writers2/atom/conv-43 writers2/event/conv-44 writers2/atom/conv-44 writers2/event/conv-47 writers2/atom/conv-47 writers2/event/conv-48 writers2/atom/conv-48 writers2/event/conv-49 writers2/atom/conv-49 writers2/event/conv-50 writers2/atom/conv-50' | tar xzf -

# 34
./run src/store.py test event,atom 0 all > logs/store_test.log && ./run src/packet.py prep test event,atom && ./run src/spans.py test test raw,B1_F,JG_F,event_all,atom_all,B1p_B,B1_B,JG_B && ./run src/store.py test event,atom 1000,1500,3000,6000 fifo,old,random,detail,density,diverse > logs/caps_test_generated.log

# 35
tar cf - src/neural.py src/common.py src/spans.py gpu.sh jobs/test assets/models.sha256 assets/mini.sha256 | SSH_SPARK 'cd ~/discovery_1213 && tar xf - && sha256sum -c --quiet assets/mini.sha256 assets/models.sha256 && bash gpu.sh neural test mini,e5,ce raw,B1_F,JG_F,event_all,atom_all' > logs/neural_test.log 2>&1

# 36
tar cf - src gpu.sh | SSH_SPARK 'cd ~/discovery_1213 && tar xf - && bash gpu.sh chunks dev' > logs/chunks_dev.log 2>&1

# 37
SSH_SPARK 'cd ~/discovery_1213 && tar cf - emb/dev' | tar xf -

# 38
./run src/rawrag.py dev dev && ./run src/spans.py limit test raw_density1000,raw_diverse1500,raw_diverse3000,raw_diverse6000,event_density1000,event_diverse1500,event_diverse3000,event_diverse6000,atom_density1000,atom_diverse1500,atom_diverse3000,atom_diverse6000,B1p_B,B1_B,JG_B && ./run src/view.py rag_dev; sha256sum -c --quiet assets/comparison-lock.sha256

# 39
tar cf - src jobs/limit gpu.sh | SSH_SPARK 'cd ~/discovery_1213 && tar xf - && for i in {1..75}; do if test -s emb/test/50/ce.json; then break; fi; sleep 3; done; test -s emb/test/50/ce.json && bash gpu.sh limits && echo START_CHUNKS && bash gpu.sh chunks test' > logs/gpu_cap_chunk.log 2>&1

# 40
./run src/history.py dev '(event|atom|raw)_(all|(density|diverse|detail|fifo|old|random)(1000|1500|3000|6000))' > logs/history_dev.log

# 41
SSH_SPARK 'cd ~/discovery_1213 && tar cf - emb/test' | tar xf -

# 42
tar cf - src gpu.sh | SSH_SPARK 'cd ~/discovery_1213 && tar xf - && bash gpu.sh extend test raw,B1_F,JG_F,event_all,atom_all' > logs/extend_test.log 2>&1

# 43
./run src/second.py prep && ./run src/compare.py test test known 'raw|B1_F|JG_F|B1_B|JG_B|B1p_B' > logs/known_test.log

# 44
SSH_SPARK 'cd ~/discovery_1213 && tar cf - emb/limit' | tar xf -

# 45
tar cf - -C generalization lme.py -C ce_transfer lme_inputs.jsonl.gz | SSH_SPARK 'cd ~/discovery_1213 && test ! -e src/lme.py && test ! -e lme_inputs.jsonl.gz && test ! -e lme_results.jsonl.gz && tar xf - && mv lme.py src/lme.py && bash gpu.sh lme' > generalization/logs/lme_gpu.out 2>&1 && SSH_SPARK 'cd ~/discovery_1213 && tar cf - lme_results.jsonl.gz' | tar xf - -C generalization/ce_transfer

# 46
./run src/sanity.py prep

# 47
SSH_SPARK 'cd ~/discovery_1213 && tar cf - emb/test/*/ext.*' | tar xf -

# 48
tar cf - src gpu.sh | SSH_SPARK 'cd ~/discovery_1213 && tar xf - && bash gpu.sh live test limit' > logs/live.log 2>&1

# 49
SSH_SPARK 'cd ~/discovery_1213 && tar cf - emb/test/*/chunks.*' | tar xf -

# 50
./run src/sanity.py verify && ./run src/rawrag.py test test > logs/rag_test.log && ./run src/view.py rag_test; tail -2 logs/live.log|tail -c 130; ls review/50; date -u

# 51
for i in {1..120}; do if test -f review/50/event_all.json && test -f review/50/atom_all.json; then break; fi; sleep 2; done; ./run src/packet.py check test && ./run src/matched.py test test > logs/match_test.log && ./run src/limited_score.py > logs/limit_test.log && ./run src/history.py test '(event|atom|raw)_(all|(density|diverse|detail|fifo|old|random)(1000|1500|3000|6000))' > logs/history_test.log

# 52
for i in {1..120}; do if test -f review/50/event_all.json && test -f review/50/atom_all.json; then break; fi; sleep 2; done; ./run src/compare.py test test generated 'event_all|atom_all' > logs/generated_test.log && ./run src/merge.py && ./run src/compare.py test test caps > logs/rankcaps_test.log

# 53
./run src/codec.py pilot > logs/codec_pilot.log && ./run src/codec.py dev > logs/codec_dev.log && ./run src/codec.py test > logs/codec_test.log

# 54
SSH_SPARK 'cd ~/discovery_1213 && tar cf - live_test.csv loads_test.csv' | tar xf -

# 55
tar cf - src deployment -C ../locomo_retrieval assets/tokenizer.json | SSH_SPARK 'cd ~/discovery_1213 && tar xf - && bash gpu.sh serve bench' > logs/serve.log 2>&1 && SSH_SPARK 'cd ~/discovery_1213 && tar cf - live_archive.csv' | tar xf -

# 56
./run src/optional.py prep; tail -1 logs/serve.log; tail -2 logs/history_test.log; date -u

# 57
./run src/second.py check && cat reread/summary.csv && ./run src/report.py > logs/report.log

# 58
./run src/optional.py verify; cat logs/report.log; cat tables/report/pattern.csv |cut -c1-182; tail -5 tests/REVIEW.md|cut -c1-180

# 59
for h in 42 43 44 47 48 49 50; do ln -f emb/test/$h/e5.npz emb/ext_test/$h/e5.npz; ln -f emb/test/$h/e5.json emb/ext_test/$h/e5.json; done; ./run src/mechanism.py > logs/mechanism.log

# 60
mkdir -p frozen/{scores,tables/review,audit} && cp -R ../locomo_retrieval/{assets,states,parts,queries} frozen/ && cp -R ../locomo_retrieval/scores/review frozen/scores/ && cp -R ../locomo_retrieval/audit/sets frozen/audit/ && cp ../locomo_retrieval/tables/cost.csv frozen/tables/ && cp ../locomo_retrieval/tables/review/main.csv frozen/tables/review/ && cp ../locomo_retrieval/{review_protocol.md,RESULTS.md} frozen/ && sha256sum -c --quiet assets/writer-lock.sha256 && sha256sum -c --quiet assets/comparison-lock.sha256 && ls frozen/assets && head -2 assets/pilot*.sha256 |cut -c1-140; ls -l ../locomo_compaction/*Astra*; ls /mnt/c/Users/'Seok-Joo Kwak'/Documents/*Astra*

# 61
./run src/half.py && cut -d, -f1-7 tables/half/summary.csv

# 62
./run src/export.py > logs/export.log && ./run tests/test_core.py > logs/core.log 2>&1 && ./run research/scaling.py > logs/scaling.log

# 63
./run src/document.py; wc -l RESULTS.md; date -u

# 64
./run tests/validate.py | tee logs/validation.log; ./run src/serve.py query deployment/42/switch.z "What games did they play?" --budget 128 > logs/retrieval_smoke.txt && ./replay.sh > logs/replay.log 2>&1

# 65
python3 research/explorer.py > logs/explorer.log && python3 research/render.py && ./run -c "from common import read,emit; emit('/tmp/locomo_disc_42.json',read('sources/conv-42.json')[0])" && ./run src/serve.py append /tmp/locomo_disc_42.z /tmp/locomo_disc_42.json && ./run src/serve.py query /tmp/locomo_disc_42.z 'What games did they play?' --budget 128 > logs/demo_smoke.txt; ls -lh REPORT.html
~~~

