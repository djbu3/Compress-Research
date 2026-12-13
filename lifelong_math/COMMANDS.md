# Executed commands and restart guide

The study ran from ~/lifelong_math. UTC times are start times, with overlap. The public branch was inspected read-only. Source-writing commands, input checks and status probes around the main programs are preserved in [invocations.json](research/invocations.json). Exactly recorded commands for the other workers are in [synthetic](synthetic/logs/commands.tsv), [LongMemEval](transfer/logs/commands.tsv) and [additional ordering](transfer/extra_order/commands.log). The [search record](papers/SEARCH.md) and [additional searches](research/parent_search.json) track prior art. Private host credentials and address are withheld. SSH_SPARK below stands for the existing pinned-key batch SSH connection to the authorized personal Spark.

## Main runs

[Raw command ledger](logs/commands.tsv). The first unit and prefix imports failed. The subsequent successful commands used the fixed source. The first portable copy lacked the saved audit directory. The second copied it. Temporary paths below are historic. Run the packaged replay in a new extraction.

~~~bash
# 2026-12-13T10:07:09Z
./measure prior ./run src/prior.py 
# 2026-12-13T10:08:13Z
./measure relpilot ./run src/lineage.py pilot 
# 2026-12-13T10:08:15Z
./measure reldev ./run src/lineage.py dev 
# 2026-12-13T10:11:22Z
./measure unit ./run tests/dp.py 
# 2026-12-13T10:11:42Z
./measure unitfix ./run tests/dp.py 
# 2026-12-13T10:11:44Z
./measure pilot ./run src/replay.py pilot 
# 2026-12-13T10:11:46Z
./measure dev ./run src/replay.py dev 
# 2026-12-13T10:12:43Z
./measure hold ./run src/replay.py hold 
# 2026-12-13T10:12:44Z
./measure reltest ./run src/lineage.py test 
# 2026-12-13T10:13:06Z
./measure thinning ./run src/replay.py thin 
# 2026-12-13T10:14:23Z
./measure geomdev ./run src/geometry.py dev keys 
# 2026-12-13T10:14:27Z
./measure geomtest ./run src/geometry.py test keys 
# 2026-12-13T10:14:45Z
./measure cpudev ./run src/geometry.py dev cpu 
# 2026-12-13T10:15:16Z
./measure projection ./run src/projection.py curve 
# 2026-12-13T10:15:38Z
./measure cputest ./run src/geometry.py test cpu 
# 2026-12-13T10:18:14Z
./measure external /home/seokjoo/jee-discovery/.venv/bin/python src/external.py 
# 2026-12-13T10:18:18Z
./measure hotpot ./run src/hotpot.py 
# 2026-12-13T10:19:00Z
./measure pgftest ./run tests/pgf.py 
# 2026-12-13T10:19:41Z
./measure pgftestfix ./run tests/check_prefix.py 
# 2026-12-13T10:19:44Z
./measure pgf ./run src/realpgf.py 
# 2026-12-13T10:21:07Z
./measure boolean_test ./run tests/boolean_test.py 
# 2026-12-13T10:21:09Z
./measure boolean ./run src/boolean.py 
# 2026-12-13T10:25:53Z
./measure history ./run src/history.py 
# 2026-12-13T10:26:36Z
./measure interleave ./run src/order.py 
# 2026-12-13T10:26:40Z
./measure slots ./run src/slots.py 
# 2026-12-13T10:26:55Z
./measure area ./run tests/area.py 
# 2026-12-13T10:27:39Z
./measure proj_check ./run src/projection.py compare 
# 2026-12-13T10:29:24Z
./measure cap_prep ./run src/capce.py prepare 
# 2026-12-13T10:31:53Z
./measure stats ./run src/summary.py 
# 2026-12-13T10:34:47Z
./measure cap_eval ./run src/capce.py eval 
# 2026-12-13T10:35:19Z
./measure final_stats ./run src/summary.py ce 
# 2026-12-13T10:36:16Z
./measure damage ./run src/damage.py 
# 2026-12-13T10:36:44Z
./measure wire ./run src/wire.py 
# 2026-12-13T10:38:47Z
./measure selfcheck ./replay.sh check 
# 2026-12-13T10:38:58Z
./measure portable bash -c cd\ \"\$1\"\ \&\&\ ./replay.sh\ cached _ /tmp/lifelong_verify.UYZszt 
# 2026-12-13T10:39:39Z
./measure portable_with_audit bash -c cd\ \"\$1\"\ \&\&\ ./replay.sh\ cached _ /tmp/lifelong_verify.UYZszt 
# 2026-12-13T10:44:05Z
./measure extra ./run src/extra.py 
~~~

## Source checks and live scoring

The projection uses the preexisting archive at the path in resources/prior.sha256. The saved corrected code has no dependency on the former failing module name. Prior to packaging, the experiment used ~/locomo_discovery. Later the launcher default was switched to the verified inputs projection. No output from the old project was edited.

~~~bash
curl --fail --location --silent --show-error --max-time 25 'https://huggingface.co/api/datasets/hotpotqa/hotpot_qa' -o resources/hotpot_src.json && python3 -c "import json;x=json.load(open('resources/hotpot_src.json')); print(x['sha'],[r['rfilename'] for r in x['siblings'] if 'validation' in r['rfilename']])"
curl -fsSL --retry 2 --max-time 180 'https://huggingface.co/datasets/hotpotqa/hotpot_qa/resolve/1908d6afbbead072334abe2965f91bd2709910ab/distractor/validation-00000-of-00001.parquet' -o resources/unopened.parquet && sha256sum resources/unopened.parquet > resources/hotpot.sha256
sha256sum PROTOCOL.md > design/protocol.sha256; sha256sum ../LoCoMo_Discovery_20261213.zip |tee resources/prior.sha256; (cd ../locomo_discovery && sha256sum -c --quiet archive.sha256) && echo "input manifest fully verified" > logs/archive.log
./run src/recheck.py prepare 42,43,44
./run src/recheck.py prepare 47,48,49; ls -lt review; cat src/replay.py; cat src/pgf.py; cat PROTOCOL.md
./run src/recheck.py prepare 50
SSH_SPARK 'date -u; nvidia-smi --query-gpu=name,memory.free,utilization.gpu --format=csv; free -h; df -h ~|tail -1; docker ps --format "{{.Names}} {{.Status}}"|head -8; cd ~/discovery_1213 && sha256sum ce/model.safetensors && ls -d emb/test'
set -o pipefail; tar cf - ce/launch.sh ce/src ce/jobs | SSH_SPARK 'mkdir -p ~/math_lifelong_1213 && cd ~/math_lifelong_1213 && tar xf - && bash ce/launch.sh' >logs/gpu.log 2>&1
set -o pipefail; SSH_SPARK 'cd ~/math_lifelong_1213 && tar cf - ce/score' | tar xf -
./run src/recheck.py check test
python3 research/project.py
python3 research/cost.py
python3 research/results.py
python3 research/explore.py
node research/check_explorer.cjs
~~~

Only the scheduled study job used the private Spark. It read the previous model directories read-only, ran the [Docker command](ce/launch.sh) and used [the matched script](ce/src/matched_ce.py). The capacity probe initially failed in the local network sandbox, then succeeded under the authorized command. Use a separate empty remote folder if regenerating. The GPU cache is keyed by compressed job hash. Preserve the original compressed job files for replay.

## Restart semantics

The launchers use checkpoints at completed and validated file boundaries. The script checks job identity for GPU scores. Other checkpoints presume identical code and inputs. A changed policy must use an independent output tree. The cached replay deliberately reconstructs summaries from saved parts. For actual fresh CPU runs in a new workspace copy run, measure, src, tests, design, inputs and ce with permissions. Begin with empty runs, audit and tables. Then execute the following successful sequence. This is guidance for reproduction, separate from the executed command ledger above.

~~~bash
./run src/prior.py
./run src/extra.py
for phase in pilot dev hold thin; do ./run src/replay.py "$phase"; done
for phase in pilot dev test; do ./run src/lineage.py "$phase"; done
for phase in dev test; do ./run src/geometry.py "$phase" keys; done
./run src/history.py
./run src/projection.py curve
./run src/projection.py compare
./run src/realpgf.py
./run src/boolean.py
./run src/order.py
./run src/slots.py
./run src/capce.py eval
./run src/damage.py
mkdir -p review
./run src/recheck.py prepare test
# Supply the frozen review/*.labels from this package only for byte-identical packets.
./run src/recheck.py check test
./run src/summary.py ce
./run src/wire.py
~~~

For new CPU hidden-state interventions, use PyTorch 2.7.1 CPU, Transformers 4.53.3 and the pinned [MiniLM files](provenance/mini.sha256). Set MLM to that model directory. For full HotpotQA regeneration, fetch the pinned file shown above, verify its SHA-256 against the original manifest, and set ARROW_PY to Python with pyarrow 26.0.1. The original URL download command saved the expected hash. Use the archived value c20b638ca82b21d04fe12e14ff417ad05153d4d215a65de54497fca4e972f7c6 for verification. The external data file and its column projections are excluded from the package. Use an empty tables/hotpot directory only in a fresh copy.

~~~bash
for part in dev test; do ./run src/geometry.py "$part" cpu; done
"$ARROW_PY" src/external.py
./run src/hotpot.py
~~~

For reruns of the earlier text generators the [writer](provenance/writer.py) uses the pinned model and session-only prompts. Reproducing them is outside this study. Use the packaged outputs for evidence evaluation. New writer strings require independent fresh evidence judgments.
