# LoCoMo retrieval-only study

Extract the entire folder, then open [REPORT.html](REPORT.html). The [evidence explorer](EVIDENCE.html) works without a server, network or model download. Choose a conversation, original question, method and cutoff. The reference citations, required premises, supporting passages and conflicts are evaluation displays. The retrieval code sees only the literal question and the indexed memory. No final answer generation is included.

[Results in Markdown](RESULTS.md) · [Protocol](protocol.md) · [Review design](review_protocol.md) · [Commands actually run](commands_run.txt) · [Examples](example_frosting.json)

This package contains the derived text of LoCoMo by Maharana et al., *Evaluating Very Long-Term Conversational Memory of LLM Agents*, ACL 2024, and AI-assisted annotations. Use the [data license](assets/LICENSE.txt) and [source manifest](assets/data_manifest.json). The upstream text-only projection excludes image captions, summaries and derived context. Use locally for research. Model weights are external. All file references below are relative to the extracted project.

## Reproduce without any model

Start with a pristine extracted copy. Check its contents before regenerating derived tables. Recompute in a second working copy because timing and gzip headers may differ. The study used WSL, CPython 3.12.14 for numerical work and Python 3.14 with markdown-it-py 3.0.0 for rendering. Only NumPy and markdown-it-py are required to rescore frozen data. The shared workstation already has both in separate environments, which the default launchers use. On another machine these commands create one environment. Installing uncached packages needs network access.

~~~bash
sha256sum -c --quiet artifact_hashes.txt
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python numpy==2.2.6 markdown-it-py==3.0.0
export RETRIEVAL_PYTHON="$PWD/.venv/bin/python"
export REPORT_PYTHON="$RETRIEVAL_PYTHON"
bash env.sh verify.py
bash rebuild.sh
~~~

The verifier checks frozen file hashes, input and question IDs, every state's text digest and ordered retrieval permutations, the exact packed size and endpoint digest, cap compliance, eligibility, the preselected sample against the extended labels, and aggregate arithmetic. The rebuild script never invokes a language model, embedding encoder or external service. It reapplies the semantic decisions, recalculates every metric and reconstructs both HTML files. A fresh review is independent work and can disagree. To inspect specific records from saved scores, use the original conversation number and zero-based question index.

~~~bash
bash env.sh inspect_question.py conv-42 eval/JG_F/029 118 --cut k20
bash env.sh inspect_question.py conv-42 eval/B1_F/029 118 --cut k1
bash env.sh inspect_question.py conv-50 eval/B1_B/030 163 --cut k1
bash env.sh inspect_question.py conv-44 eval/B1p_B/012 70 --mode auto --cut b256
bash env.sh inspect_question.py conv-41 pilot/C2_B/003 0 --cut full
~~~

## Reproduce the indexes and latency measurements

The existing memory projection and all search results are included. Standalone indexing requires the exact MiniLM files. The CPU environment lock was copied from the installed local research environment. If needed, the fetch helper downloads only missing files from the pinned revision and checks each SHA-256. Existing nonmatching files cause a hard error. Work in a copy for the timing rerun.

~~~bash
uv pip install --python .venv/bin/python --extra-index-url https://download.pytorch.org/whl/cpu -r requirements-cpu.lock
python3 encoder_files.py encoder
export MINILM="$PWD/encoder"
bash env.sh segment.py
bash env.sh retrieve.py
bash env.sh test_search.py
bash env.sh deployment.py
bash env.sh incremental.py
bash env.sh deployment.py rank/conv-42/eval-JG_F-029.index "What kind of frosting did Joanna use on the cake she made recently in May 2022?"
bash rebuild.sh
~~~

The last deployment command demonstrates a query that has no access to benchmark labels, source turns or other stored states. Search consumes a self-contained file with a little-endian header, UTF-8 memory, cumulative byte ends, then the FP16 matrix. The caller provides the original question. Per-passage Qwen lengths are computed from these bytes at index load. Model files are shared installation assets. All passage-specific persistent retrieval costs are charged. Exact search is stable in original order for ties. Floating point differences across processors or batching can perturb near-ties. An independent replay with only the preceding state is stored in causal/. If regenerated ranks change, the blind subset audit and its textual packets remain specific to the archived run.

To reproduce the initial text and charge projection, optionally place the earlier LoCoMo_Compaction_20261213 archive in the sibling locomo_compaction directory. The following checks the original input hashes and reads only the saved memory traces and original isolated questions and dialogues. Run it before rebuilding the indexes, in a working copy.

~~~bash
python3 project.py ../locomo_compaction
bash env.sh segment.py
python3 references.py conv-26 conv-30 conv-41 conv-42 conv-43 conv-44 conv-47 conv-48 conv-49 conv-50
sha256sum -c --quiet decision_lock.sha256
~~~

## Independent semantic judgments

The authored references are in refs/conv-N.txt. Single bars separate required atoms and double bars separate alternative sufficient sets. Each atom starts with supporting dialogue coordinates. X rows have a reason for exclusion. N rows define benchmark foils. The exports in audit/sets/ preserve the original citations separately. The panel entered scoring only when a full reference path had become available. A later path can change eligibility of that path only. Source turns cited for timing remain offline.

The separate readers used masked method names and marked visible support or conflict groups. Their entries under checks/, extended/, extra/ and mid/ use claim:passage+passage,alternative,!conflict. Omission means insufficient evidence. The blind keys live in separate folders. Reading notes, prior exposure and command histories are included in reviewer subfolders and refs/A, B and C. The initial sample and primary review used the same readers for the overlapping cases. A later check in subsets/ reads retrieved text alone. A separate source audit appears in checks/exclusions, checks/dev_exclusions and checks/positive_B and positive_C. Independence is procedural. Reviewers were Codex agents. No human gold standard, real-time reviewer billing or claim of exhaustive paraphrase detection is available.

The cached automated semantic verification used a separate 8B checkpoint and a three-way NLI screen. Nomination uses the entire collection of isolated passage texts within a history for efficiency, including later texts. No evidence from a later state is credited in an earlier state unless the same group of literal texts exists in the earlier state in order. The historical measurement is retrospective and candidate coverage can depend on the available collection. Ranking never reads proposals or evaluation material. The verifier handles only one claim at a time and is unable to answer benchmark questions. A single E, N or C label is saved with its three normalized scores. Full-history memory construction is never rerun.

### Optional GPU reproduction

The caches suffice for all results. To replicate inference, use a fresh working directory on a compatible personal Spark with a local Docker image matching the archived digest, named vllm/vllm-openai:qwen38. The scripts expect the root ~/retrieval_1213 on that machine and use no container network. Keep the actual run intact. Use a separate copy or user directory if one already exists. The wrapper scripts download the two pinned model revisions before launching the offline containers. The CPU stage uses the same encoder files as retrieval. Cached scores can differ in a new environment. Do not mix old eligibility labels, thresholds, hashes and new proposals.

~~~bash
all=(conv-41 conv-26 conv-30 conv-42 conv-43 conv-44 conv-47 conv-48 conv-49 conv-50)
ssh "$SPARK" 'bash -s' < download.sh
ssh "$SPARK" 'bash -s' < download_judge.sh
tar cf - screen.py support.py spark_screen.sh tasks nli.sha256 | ssh "$SPARK" 'cd ~/retrieval_1213 && tar xf - && (cd nli && sha256sum -c --quiet ../nli.sha256)'
ssh "$SPARK" bash retrieval_1213/spark_screen.sh "${all[@]}"
ssh "$SPARK" 'cd ~/retrieval_1213 && tar czf - screen' | tar xzf -
bash env.sh recommend_spans.py sim "${all[@]}"
bash env.sh recommend_spans.py make "${all[@]}"
sha256sum -c --quiet decision_lock.sha256
tar cf - labels.py classify.py support.py candidates tasks spark_classify.sh judge.sha256 | ssh "$SPARK" 'cd ~/retrieval_1213 && tar xf - && (cd judge && sha256sum -c --quiet ../judge.sha256)'
ssh "$SPARK" bash retrieval_1213/spark_classify.sh "${all[@]}" > judge1.log 2>&1
ssh "$SPARK" 'cd ~/retrieval_1213 && tar czf - decisions' | tar xzf -
bash rebuild.sh
~~~

The GPU process was run on a GB10. The inference log records PyTorch, Transformers and vLLM versions. The audit candidate nomination stage uses a distinct MiniLM similarity array. Only complete literal witness groups receive credit. Cache storage and the decision labels belong to the research package. They are never used at retrieval time. Model weights and downloaded files remain in the personal Spark workspace for reproducibility.

## File and score guide

| Path | Meaning |
| --- | --- |
| tables/panels.csv | All original questions, cited evidence, supplied references, alternatives, eligibility and exclusions |
| tables/review/facts.csv | Reviewed per-atom evidence groups, conflicting records, first ranks, cutoffs and question verdicts |
| tables/auto/facts.csv.gz | Same format for all eligible states, with the independent automatic verdicts |
| tables/review/questions.csv | One reviewed question and state per row, with fractional scores, first witnesses and all cutoffs |
| tables/review/main.csv, paired.csv, by_conversation.csv and aggregate.csv | Endpoint, paired, per-history and complete category tables with pooled and equal-history metrics |
| tables/review/joined.csv and pareto.csv | Full cost and recall joins, nondominated methods and all dominators |
| tables/review/depth.csv, budget_fit.csv and min_records.csv | Offline minimums from confirmed sufficient combinations |
| tables/review/age.csv and sensitivity.csv | First-eligible age bands, uncertain references, alternative paths and denominator checks |
| tables/auto/history.csv, session.csv and lifetimes.csv | Every successive update, every retrieval cutoff, and per-question time series |
| tables/reliability.csv, subsets.csv and adjacent.csv | Cross-verifier errors, fresh isolated reads and blind mid-history transitions |
| tables/storage.csv, cost.csv, cost_per_conv.csv | Packed size, original generation and online verification, live CPU timing |
| tables/offline.csv | Separate cached semantic evaluation counts and interval timings |
| scores/review and scores/auto | Compressed JSON Lines, one state per line with all supporting and conflicting groups plus cut-specific judgments |
| rank/conv-N | Packed endpoints, hash manifest, full question rankings and prefix budgets for every distinct saved state |
| states and charges | Exact memory strings, earlier trace paths and attributed update costs, including errors |
| decisions, candidates, screen, similarity, tasks | Class probabilities, candidate groups, dense NLI matrices, audit-only similarity and the text inputs that generated them |
| assets, audit, queries, parts | Provenance, evaluation-only inputs, question-only projection, losslessly segmented text with byte lengths |

The verdict order is full, k1, k3, k5, k10, k20, b64, b128, b256, b512, b1000. E means complete and uncontested, M means insufficient and C means incomplete with incompatible evidence. A complete route wins even if another route has a conflict. The positive mask ignores contradiction. The conflict mask marks a conflict in any eligible route. First-rank pairs hold the earliest completion rank of a supporting or conflicting witness. For example, [[1,2],[4]] means lines 1 and 2 jointly suffice, or line 4 alone. The earliest completion of a group is the latest rank of its members. Passage references in evidence groups start at one. Raw ranking arrays and the IDs in parts/ and audit/sets/ start at zero. Query IDs always start at zero.

Arm IDs are B1p_B for the capped digest, B1_B for the capped list, JG_B for capped joint greedy, B1_F for the uncapped patch, JG_F for uncapped joint greedy and raw for dated raw dialogue. The primary seven histories are 42, 43, 44, 47, 48, 49 and 50. Development histories 26 and 30 have 19 sessions each. History 41 has 32 raw prefixes, while compressed results stop after the third session. Pilot, failed pilot, paired alternatives and policy reconstructions have separate keys. A sample policy cost uses the original shared initial generation and that policy's verification. Paired update latency is the saved one-step timing and does not add speculative shared-call latency. A method's logical charge is not the incremental bill for a shared research run. CPU ranking timings and historical Spark writing times were observed on separate runs. No artificial end-to-end sum is presented.

The [validation record](QA_CHECKS.md) describes earlier failed checks, superseded work and replays. The internal artifact_hashes.txt refers to this diagnostic. The assets/artifact_hashes.txt manifest belongs to the previous construction study. All recorded timing metrics belong to the run in the archive.
