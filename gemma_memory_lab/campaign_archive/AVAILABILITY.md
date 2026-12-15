# Storage, recovery and omissions

## Frozen boundary

The manifest enumerates **5,846 original paths**. Local lab files include the 329 tracked originals at a497edf, plus every study file in data, banks and runs, including ignored and temporary research outputs. It also covers four raw dependencies and the two Spark workspaces. Separate fixed reader and judge model directories were included. Unrelated studies in the repository and unrelated projects on the two machines are outside this boundary.

| Origin | Paths | Original size in bytes | Location or treatment |
|---|---:|---:|---|
| lab | 4,791 | 1,095,391,266 | Snapshot of gemma_memory_lab, including both run roots |
| raw | 4 | 280,785,265 | LoCoMo, LongMemEval-S cleaned and the earlier BEAM chat and probes |
| spark | 755 | 16,903,693,409 | Authorized Spark account, ~/gemma4lab_1214_1411 |
| precursor | 272 | 32,038,222,659 | Authorized Spark account, ~/gemma_lab_20261214 |
| reader | 7 | 5,205,938,430 | Spark ~/locomo_1213/model |
| judge | 17 | 21,945,278,616 | Spark Hugging Face cache, pinned revision in [MODELS](MODELS.md) |

Duplicate paths count once per origin. The byte totals include repeated weight files and partial downloads. They are unsuitable as a measure of unique research content. Git or its history resolves 3,790 of the paths by exact hash. Of those, 3,453 have a byte-identical archive member. There are 1,772 paths available only in restricted recovery storage, 38 third-party model references and 246 host-only cache or interrupted download entries.

## Authorized recovery copy

An independent copy of **5,562 files** is on the original user's WSL Ubuntu storage, under `~/.local/share/gemma-memory-archive/20261214-a497edf/`. It includes the original lab tree, four source files, 743 Spark files and 24 precursor files. It is accessible only under the authorized account and filesystem permissions. It is local storage with no off-site retention guarantee. It is not a GitHub release or a cloud bucket. The two Spark originals remain in place.

The unencrypted, owner-only recovery package is `private.tar.gz`, 592,542,028 bytes, SHA-256 `6931b497ecf957c770e9390caefd1624feb7b5e26a3529842d43749f43dbe93a`. A directory copy under `snapshot/` and the package checksum sidecar are adjacent. Use the [restore instructions](REPRODUCE.md) in that authorized environment. Researchers with GitHub access alone need authorization to access the source data and the account or an approved private transfer from its custodian. Do not post the recovery package, keys or connection details to GitHub.

Restricted files include raw source utterances, annotated references, exact natural prompt payloads and response strings, natural session banks, execution logs, labels tied to raw text, feature arrays and token-level inputs. These materials can expose source text or internal configuration. Derived public tables use hashes, numeric scores and restricted vocabularies. They remain research data for authorized use. Hashing an identifier is pseudonymization, not a guarantee against linkage.

## Inputs and absences

* The [source guide](../runs/access-20261214/NEXT.md) gives the four byte hashes. Obtain approved copies from the custodian or the respective distributions of [LoCoMo](https://github.com/snap-research/locomo), [LongMemEval cleaned](https://huggingface.co/datasets/xiaowu0162/longmemeval-cleaned) and [BEAM](https://huggingface.co/datasets/Mohammadta/BEAM). The later [BEAM 100K file](https://huggingface.co/datasets/Mohammadta/BEAM/tree/3205395e897e7318c7b094ef4e6047b9b82dbb03) by Mohammad Tavakoli and collaborators is a separate dependency. Respect its [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) terms. Exact original upstream revisions for the four early files were not captured. Match hashes before comparing.
* No third-party base model, historical DPO weights, corporate mnemo checkout, private endpoint, SSH configuration or key is included. The independent deltas are stored separately. Model-cache shards can be fetched from [pinned upstream distributions](MODELS.md). The 239 obsolete parts, two partial weights and five remote Python bytecode files are hash references only. They are unnecessary for replay.
* Credentials, .env, private local configuration, shell histories, the WSL virtual environment and WSL Python caches were deliberately excluded from archival reads and checksums. Python packages are enumerated separately. The existing example configuration contains placeholders.
* Early stopped workers left progress counters, logs or launch records. No per-answer rows can be recovered where the worker never finalized them. Two progress files differ between WSL and Spark, as does r/ready.json. Both originals are preserved. Every final job and result pair matches across the two current copies. No raw network transcript or hidden provider metadata was logged for Luna. The exact READY console preflight survives as a log statement. The archived API objects are the fields that the client persisted.
* Original ridge fits were ephemeral. Reconstructed parameters are marked in the archive. Per-example patch directions are rederived inside the worker. No separate optimizer state, full tuned checkpoint, or independent human grading dataset existed in the inventoried trees. The design and initial results for the unavailable historical system are preserved as claims only.
