# Natural-language evaluation

This directory holds independent ranking and scoring adapters. It is private AI-authored work. Read [the frozen plan](PLAN.md), [the run log](LOG.md) and [the commands](logs/commands.tsv) before reading results. Development scores measure replay fidelity and separation of controls. The identity placeholder in reserved.py has zero learned parameters and gives no evidence for a new algorithm.

## Prior private LoCoMo evidence

The runner consumes the earlier writer_loss archive, defaulting to $HOME/writer_loss. Override WRITER_LOSS and PYTHON_BIN for another machine. Use Python 3.12 with NumPy 2.2.6 and tokenizers 0.21.4, GNU time, timeout and Bash. The earlier private archive contains source dialogues, previous model outputs, QA and reviews. No previous remote inference is repeated. No QA is generated.

The constructor processes only the current session and serialized existing state. It appends the earlier Qwen3-4B event or atomic draft, or normalized raw turns. It checks the prior chain hashes at every update and verifies final passages against the stored snapshots. The algorithm never consults future dialogue, targets or reviewed evidence. The ranker recomputes BM25 or takes cosine scores from the exact intfloat/e5-small-v2 FP16 keys and archived query embeddings. The separate pair control uses the original same-report-date overlap construction, BM25 top 32 and cached MS MARCO MiniLM-L6 predictions, with deduplication at record emission. Dense and pair control grades and charged prefix positions are checked against the available original outputs. [The prior development pair summary](assets/pair_dev.csv) was extracted with reference.sh from the earlier locomo_discovery archive. Its source checksum is stored adjacent to it.

For all scored demands the old semantic evidence judgments apply to identical text and ordering. The grader permits alternative sufficient routes, each requiring all premises. A premise needs a full supporting record group and fails on a complete incompatible group. The original label adjudication by AI readers is fallible. Open-domain retrieval concerns only the personal premise. Negative foils are excluded from positive rates and scored separately.

### Development sanity

History-macro percentages for the 212 positives from 26 and 30. The two histories give a small separation check. Methods share their respective serialized states. Only the dense arm requires persistent vector keys. The other indexes are reconstructed at load.

| Prior representation | Mean serialized tokens | Full | BM25 at 256 | Coverage | Feedback | Lexical graph | E5 single | Pair CE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| E0 | 3,712.5 | 61.51 | 40.93 | 40.93 | 42.02 | 42.02 | 49.01 | 50.21 |
| Atomic | 7,412.5 | 76.08 | 42.93 | 41.47 | 43.90 | 43.60 | 52.94 | 51.31 |
| Raw | 12,580 | 99.27 | 47.41 | 49.23 | 47.71 | 48.07 | 55.61 | 68.61 |

[Stratified scores](outputs/locomo.dev.summary.csv) · [Cache timings](outputs/locomo.dev.timing.csv) · [Individual grades](outputs/locomo.dev.jsonl). All 304 original questions, including nonpositive items, entered the timing denominator for each represented memory. Prior token charges and settings are retained. Timing includes local ordering work. The previous encoding, CE inference and writer calls are not repeated or measured here. Full execution of the two-history development check was 3.38 seconds. It checked 3 × 2 final states after 114 total session updates, 304 input questions, 8 orderings per memory and 212 positive questions. The 7 previous comparison histories remain a policy-holdout transfer check only. They were examined by earlier studies.

## New MuSiQue-Ans check

[Trivedi et al., TACL 2022](https://aclanthology.org/2022.tacl-1.31/) design connected multi-hop questions. The [official repository](https://github.com/StonyBrookNLP/musique) specifies CC BY 4.0. This adapter reproduces the [official support-target extraction](https://github.com/StonyBrookNLP/musique/blob/main/evaluate_v1.0.py) using the marked paragraph indices. We measure retrieval of every marked paragraph. This differs from official support F1. A marked set is an annotated route. Unmarked wording may be sufficient even if it fails this proxy, and a supplied route need not be uniquely necessary. The question-specific candidate pools already contain supporting paragraphs, so complete in-store preservation is tautological when stored intact. No answer inference or real temporal updates are measured on this source. The project checked for prior local copies before obtaining the public development split. We cannot certify that no model has ever seen the release.

The 30,439,728-byte file was fetched from [voidful/MuSiQue](https://huggingface.co/datasets/voidful/MuSiQue/blob/main/musique_ans_v1.0_dev.jsonl) with SHA-256 15fa63794d18a94ce12411aca6e2327e65b6e83b0b1490efab3f1962e48abf3b, matching the separate [dgslibisey mirror](https://huggingface.co/datasets/dgslibisey/MuSiQue/blob/main/musique_ans_v1.0_dev.jsonl). This is cross-mirror verification. The original Google Drive zip was not separately verified. The data are excluded from the local Git history. For benchmark replication run bash fetch.sh once, which downloads only the public development file. Paragraph display order, title concatenation, subset selection and scoring are documented in PLAN.md. The example smoke tests use only invented questions. Their percentages are irrelevant.

## Reproduction and interface

From this directory, run the following checks. For the listed commands requiring helper scripts, preserve executable bits when extracting the archive. PYTHON_BIN must be an absolute path.

```bash
sha256sum --check plan.sha256
./timed controls smoketest.py
./timed lsmoke locomo.py --smoke
./timed mdebug musique.py --smoke --size 32
./timed ldev locomo.py --development
./timed lsummary_smoke summarize.py locomo --smoke
./timed msummary_smoke summarize.py musique --smoke
./timed lsummary summarize.py locomo --development
```

A model supplies a Python module inside transfer. It defines a class `Policy(records)` initialized with an immutable tuple of only visible strings. Each call `rank(question, costs, scores)` receives just the current original question, a tuple of per-position integer Qwen charges for records joined with terminal newlines, and a read-only array of float32 relevance scores of shape (n,). The scores are aligned to positions, with higher better. LoCoMo invokes the same intervention separately with BM25 and E5 cosine scores. MuSiQue uses BM25. Return a one-dimensional descending permutation of all integer record positions, from 0 to n−1, without repetition. Do not modify the model after seeing a query, load other data or retain earlier requests. Cached policy objects can retain only reusable per-state index features. The evaluator rejects malformed arrays. The interface is reviewed code rather than a security sandbox.

Reported prefix length stops before the first overflow. JSONL status vectors use full, k = 1, 3, 5, 10, 20, B = 128, 256, 512 and 1000. E, C and M denote complete unconflicted support, unresolved conflict and missing support. MuSiQue stores the nine retrieval cuts in complete, with a separate full field. Methods share identical prefixes of their own rankings. The summary script computes 10,000 paired bootstrap samples, fixed seed 200617. Duplicate evidence chains can induce dependence. Two- and seven-history intervals have low precision. All reported costs exclude prior GPU work and any remote API. No retrieval keys are needed for MuSiQue. Its total uncompressed bytes include the title, paragraph and both separators. Arrays of grades, ranks, timers, indices and sampled question keys are evaluation traces only.

### Frozen validation commands

These commands are illustrative until the project freezes a real module. Replace NAME with the approved basename. Use a clean directory with no earlier freeze.json. The last four commands score the locked cohorts and summarize. The runner hashes the local Python modules, plan, shell entry points, old archive manifest and software versions. Repeating --final refuses to overwrite an existing output file. A partial run can continue at the next completed history-arm or pool with --resume, under the unchanged manifest.

```bash
./timed candidate_lsmoke locomo.py --smoke --policy NAME
./timed candidate_msmoke musique.py --smoke --size 32 --policy NAME
./timed freeze core.py --freeze NAME
./timed final_l locomo.py --final --policy NAME
./timed final_m musique.py --final --policy NAME
./timed final_ls summarize.py locomo --final
./timed final_ms summarize.py musique --final
```
