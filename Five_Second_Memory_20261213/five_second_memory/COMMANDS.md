# Reproducing the private study

Run in Linux or WSL on a case-sensitive filesystem. The extracted archive has one parent directory with the study, a restricted copy of the prior writer inputs and a prior comparison report. These are private. No network connection is required for the recorded experiments once the Python environment is available.

The research interpreter used Python 3.12.14, NumPy 2.2.6 and tokenizers 0.21.4. The reader builder used the system Python with markdown-it-py 3.0.0. Use Bash, Git, GNU time, timeout, sha256sum and Node for the optional JavaScript check. Set PYTHON_BIN to the absolute Python path or use the existing research virtual environment selected by run. The Qwen tokenizer and license are in assets. The runtime is pinned to one BLAS thread and PYTHONHASHSEED=0.

## Verify first

In the extracted parent folder, check the release manifest. Keep that folder unchanged. A full old writer manifest is present for provenance. Only the files needed here from that project were packaged, so verify the **outer** manifest.

```bash
sha256sum --check --quiet MANIFEST.sha256
export WRITER_LOSS="$PWD/writer_loss"
cd five_second_memory
export PYTHON_BIN="$HOME/MEMORY_RESEARCH/.venv/bin/python"
sha256sum -c --quiet neural/weights.sha256
./run research/audit.py
node research/check.cjs
bash research/clean.sh
```

On another machine use an isolated Python 3.12 environment with the packages from requirements.txt, set PYTHON_BIN to its executable and run markdown scripts under the environment with markdown-it-py. If a ZIP client dropped mode bits, run `chmod +x run trial batch transfer/run transfer/timed` in the study. [Clean validation](logs/clean.log) checked the environment, perturbations, finite differences, exact enumeration, classical gate and all 47 smoke entries. It refitted the linear model independently and compared every parameter and all development item results. It never called the final ranker on a hidden item.

## Fresh replay with frozen weights

The commands below create a different directory, using the same code and measured fitted models without the old score caches. All rankings were frozen before final evaluation. The logs give actual timestamps and exact commands. These replay instructions group them by function. A replay does not create fresh test data.

```bash
base=$PWD
dest=$(mktemp -d)/study
python3 research/setup_copy.py "$dest"
cd "$dest"
git init -q
git -c user.name=Reproduction -c user.email=private@localhost commit --allow-empty -qm 'Replay'
bash gate.sh
./batch lex
./batch bridge
./batch route
./trial exact tests/exact.py
./batch posterior
bash neural/repro.sh smoke
bash neural/repro.sh rep
bash packing/launch smoke
bash packing/launch dev
for n in 0 1 2; do bash packing/launch rep$n P12 P14; done
./run packing/replication.py
for s in tiny dev rep; do
  ./trial pairs-$s-v2-0 order/pairs.py "$s" 0
  if [ "$s" = rep ]; then
    ./trial pairs-rep-v2-1 order/pairs.py rep 1
    ./trial pairs-rep-v2-2 order/pairs.py rep 2
  fi
  ./trial read-$s-v2 order/readout.py "$s"
done
./trial repsmoke replicate.py tiny
./run replicate.py rep
./trial postsmoke postrep.py tiny
./run postrep.py rep
./trial final-smoke finalrun.py --smoke
/usr/bin/time -f 'exit=%x wall=%e user=%U system=%S maxrss_KB=%M' -o logs/final.time ./run finalrun.py --final >logs/final.log 2>&1
./run research/tables.py
./run research/diagnose.py
```

If interrupted, resume using the same command on unchanged code. The search and replication runners reuse complete compressed files. Only reuse caches under identical code. The final runner checks a code and weights signature and refuses a second invocation after its completion marker. Each of the 282 blocks is written atomically. The score audit additionally requires transfer/freeze.json from the following section.

## Natural-language replay

The recorded LoCoMo source is the prior private writer archive. The extracted WRITER_LOSS directory keeps its original manifest hash, required source modules, reviewed evidence groups, writer snapshots, dense scores and pair predictions. The MuSiQue mirror was obtained using bash transfer/fetch.sh. Its matching file is already packaged privately. [Data notes](transfer/README.md).

```bash
cd "$dest/transfer"
./timed controls smoketest.py
./timed ldev locomo.py --development
./timed lsummary summarize.py locomo --development
./timed candidate_lsmoke locomo.py --smoke --policy navigation
./timed candidate_msmoke musique.py --smoke --size 32 --policy navigation
./timed candidate_ls summarize.py locomo --smoke
./timed candidate_ms summarize.py musique --smoke
./timed freeze core.py --freeze navigation
./timed final_m musique.py --final --policy navigation
./timed final_l locomo.py --final --policy navigation
./timed final_ms summarize.py musique --final
./timed final_ls summarize.py locomo --final
cd ..
./run research/audit.py
```

Append --resume to an interrupted final ranking command only. The transfer freeze binds Python versions, code, scoring plan and old writer manifest. No inference endpoint, API key or GPU is required. Archived semantic judgments transfer only to the exact same record text.

## Independent model fitting

Use a separate clean copy. Model JSON includes elapsed time and therefore its hash changes after refitting. The original sealed adapter deliberately rejects such changes. Compare the actual NumPy arrays, as the clean test does. The refit commands used in the experiment were

```bash
cd "$base"
train=$(mktemp -d)/study
python3 research/setup_copy.py "$train"
cd "$train"
git init -q
git -c user.name=Reproduction -c user.email=private@localhost commit --allow-empty -qm 'Replay training'
bash neural/jobs.sh smoke
bash neural/jobs.sh dev
bash neural/jobs.sh sensitivity hard
```

The primary fit uses 640 program targets and seed 810 at rate .035. The sensitivity reruns use seed 411 and rate .012 as well. To regenerate a complete development ledger, copy neural/ledger.jsonl from the training copy into the matching frozen replay's neural directory before the export script. Use the original archived package to reproduce the original timing tables.

## Export from archived traces

These analysis commands run on copies of the original score files. They have no access to additional learned parameters or labels. The clean synthetic and natural checks, HTML plot validation and all report builders are local.

```bash
python3 research/ledger.py
./run research/tables.py
./run research/diagnose.py
python3 research/frontier.py
python3 research/report.py
python3 research/explorer.py
node research/check.cjs
python3 research/render.py
```

## Exact logs and formats

* [Core commands](logs/commands), [timed results](tables/jobs.csv), [warm methods](logs/jobs.jsonl), [neural](neural/logs/commands), [packing](packing/logs/commands) and [transfer](transfer/logs/commands.tsv). The root log records argv joined with spaces, including a setup-only Python -c expression. Neural entries are the arguments to ./run. Packing rows are stage and contrast ID as consumed by packing/launch. [Local history](HISTORY.txt).
* [Merged ledger](LEDGER.csv) links by ID to [warm contrasts](logs/dev.jsonl), [learning](neural/ledger.jsonl), [packed representations](packing/dev.csv) and [mirrors](order/dev.json). The neural stability jobs, grid calibration, repeated seeds, negative checks and debugging do not add to the design count.
* Hidden files are gzip JSON, named by zero-based block and policy with a hyphen in place of a colon. Each history stores its seed, family and steps, followed by query items with position i, category, top 20 zero-based record positions, first satisfying rank and token count, minimum feasible charge, and scores. Recover synthetic text with world.make(seed,family). The large sentinel 10000000 denotes unavailable evidence. Raw transfer traces preserve the delivered order and graded status for each query. [Protocol](PROTOCOL.md).
