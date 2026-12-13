# Bounded memory compaction on LoCoMo

After extracting the ZIP, open [START_HERE.html](START_HERE.html) for the offline report and trace viewer link. The Markdown sources are [RESULTS.md](RESULTS.md), the [main tables](eval/TABLES.md), the [pilot and ablations](ABLATIONS.md) and the offline [trace explorer](EXPLORER.html). All paths are relative to this directory. Keep this research package local. It includes dialogue and questions from Maharana et al., ACL 2024, under [CC BY-NC 4.0](offline/upstream/LICENSE.txt), together with AI-generated outputs. Attribution and preprocessing are in [QA_PROTOCOL.md](QA_PROTOCOL.md). Model weights are separate.

## Verify the saved run

In WSL or Linux, use Python 3.12. Exact build versions are in requirements.txt. These operations do not call inference or change stored results. Verify the archive before rebuilding any reports. On a clean copy, the uv commands need either cached wheels or network access. Skip them if the environment is already prepared.

```bash
sha256sum -c --quiet artifact_hashes.txt
chmod +x run_local.sh
uv venv --python 3.12 .venv
uv pip install -r requirements.txt
python3 ledger/freeze.py --check
./run_local.sh tests.py
./run_local.sh -m unittest test_data test_qa_batch test_blind
./run_local.sh verify_artifacts.py
```

The source dataset, scorer and model digests are in data_manifest.json, model_manifest.json and model_hashes.txt. The 10 isolated inputs contain no QA, summaries, observations or captions. See exposure_manifest.json, split_manifest.json and inventory.md for lineage and earlier study overlap. The written [research brief](handoff.md) includes the launch instruction in Section 14. The files from the original source repository that were used in kernel checks are in reference/.

## Reading a trace

For example, `pilot/conv-41/C2_B/002.json` is one actual update. Find the exact serialized state string in `memory`. This UTF-8 text, with one trailing newline per record, is all that carries forward. The runner numbers lines temporarily for addressing. The reporting date or any retained metadata within a line counts toward the cap. File sizes include detailed measurement data unavailable to future updates. Only the memory string is passed to the next update. The text-token diagnostic sums lines without delimiters, including dates as part of their text.

- `calls` includes the exact prompts, unmodified responses, structural decoding grammar, usage, failure and timing records. `shared` means an identical same-step request was charged to this arm but submitted through another. `seconds` on the update measures observed elapsed time through commitment, excluding research file writing and QA. JSON bodies with interleaved console output remain intact because each transition uses an individual atomic file.
- `facts` holds transient current descriptors, supporting turns, local evidence and unchanged historical lines. `pool` maps immutable candidate IDs to their text, hashes, claimed targets, costs and independent screening details for merges. The prefix h identifies a historical line, n a generated atom, c an initial merge, and t a targeted proposal. The previous memory does not gain access to an accumulated fact ledger. A historical line can carry several assertions. Reusing whole lines changes the meaning of one row relative to a new atom.
- `initial` in priced arms contains the restricted LP and integer result. `edges` is sparse column-to-row incidence. `prices` contains provisional duals. `provisional` shows which new texts were likely to be stored. `judgments` records local grounding, source support of each target and target retention, in that order. Each Y applies to the corresponding claim in order. N and U never admit an edge. `final` excludes unchecked candidates. `continuation` is the partial result after a failed F full-cover attempt, before any uncredited contextual source fallback. For a failed full cover, use the continuation to count actual audited omissions. `source_fallback` lists appended turns. `proposals` in direct arms records schema and exact cap checks. Direct arms have no audited matrix.
- The approved transcripts for construction live in inputs/. The answerer receives only P6, the final state and one question. The offline/ folder contains separate QA and scorer resources. The ledger/, expert/ and blind/ folders are evaluation-only. The controller enforces these roles by module and argument boundaries, without operating-system isolation. Raw readers and logs remain available to researchers.
- The main run directory eval/ has an individual file per transition and separate summaries, usage.csv, failures.jsonl and robustness.csv. Each row in all_metrics.csv joins final metrics for one trajectory. The qa/eval/ tree contains raw predictions, scores, usage and elapsed time. Its eval/ subfolder contains scoring summaries. The scored blind/eval/ tables link each full-recovery judgment to memory lines and each sampled assertion to its evidence and decision. See BLIND.md and ledger/README.md for sampling rules. The EXPLORER.html file is a portable view and does not replace raw logs.

## Rebuild figures and tables after inference

```bash
./run_local.sh summarize.py pilot dev short prose eval
./run_local.sh checks.py pilot dev short prose eval
./run_local.sh paired_report.py
./run_local.sh verifier_report.py
./run_local.sh facts_report.py pilot devjoint devdirect eval
for run in dev short prose
do
  ./run_local.sh qa_summary.py "$run" --split dev
done
./run_local.sh qa_summary.py eval --split eval
./run_local.sh qa_budget.py
./run_local.sh diagnostics.py
./run_local.sh closed_pool.py
./run_local.sh evidence_origin.py
./run_local.sh tables.py dev
./run_local.sh tables.py eval
python3 explorer.py pilot dev short prose eval
node explorer_verify.js
# Optional browser edition, with markdown-it-py 3.0.0 available to python3
python3 render_report.py
```

## Reproduce model inference

Use a clean copy with separate output folders. Do not mix new stochastic runs with stored data. The exact experiment command sequence and failures are in commands_run.txt. These commands assume an already authorized personal server. The local server was the Docker image in model_manifest.json, using the pinned model, loopback port 18723, a 32,768-token context and continuous batching. Do not run on a shared host without available capacity. Check that the model and container hashes match. The SSH name below stands for the personal Spark login. An SSH configuration may supply an identity file.

```bash
ssh "$SPARK" 'bash -s' < spark_download.sh > fresh_hashes.txt
diff model_hashes.txt fresh_hashes.txt
ssh "$SPARK" 'bash -s' < launch.sh
ssh -N -L 127.0.0.1:18723:127.0.0.1:18723 "$SPARK"
```

Keep the tunnel running. In another terminal, wait for a successful health check. Run the frozen campaign in an empty working copy containing the code and hashed assets, without eval/, qa/eval/ or blind/eval/. For example, from the directory with saved results, copy only the required inputs into a new directory.

```bash
mkdir fresh
cp *.py *.sh *.json *.yaml *.md requirements.txt fresh/
cp -r inputs offline ledger fresh/
cd fresh
uv venv --python 3.12 .venv
uv pip install -r requirements.txt
curl --fail http://127.0.0.1:18723/health
bash campaign.sh
```

The new comparison checks the frozen manifest, reads 35 chains in parallel, saves traces, prepares fresh anonymous packets, and runs all final questions. A rerun with the same weights may return different text under concurrent decoding. Old labels apply only to exact old packets. Follow BLIND.md to annotate any new outputs. In a new comparison-only copy, after annotation use the commands below.

```bash
python3 blind.py score blind/eval
./run_local.sh facts_report.py eval
./run_local.sh diagnostics.py
./run_local.sh closed_pool.py
./run_local.sh evidence_origin.py
./run_local.sh tables.py eval
python3 explorer.py eval
```

To stop only the benchmark server after finishing, use `ssh "$SPARK" docker stop locomo-1213`.

To reproduce the corrected pilot or earlier development conditions, take their versioned source snapshots in pilot/config/, dev/config/, short/config/ or prose/config/ into a separate clean copy before launching the commands for that phase. For the first failed pilot, use its archived common.py, construct.py, prompts.py and chain.py. The devjoint and devdirect directories are auxiliary review views of existing states. They do not represent additional inference. The project does not train any model, use external retrieval at answer time, or call a paid inference service.


## Optional review views

The ZIP stores a map of the original development review symlinks. Verification and reporting work from the base trajectories and blind labels. To recreate those views for manual inspection on Linux, run the following from the project root.

```bash
python3 - <<'PYTHON'
import json
from pathlib import Path
for name, dest in json.load(open("review_view_links.json")).items():
    p=Path(name)
    p.parent.mkdir(exist_ok=True,parents=True)
    if not p.is_symlink():
        p.symlink_to(dest, target_is_directory=True)
    assert p.is_dir()
PYTHON
```
