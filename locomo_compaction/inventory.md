# Phase 0 inventory and independent checks

## Project lineage

The GitHub connector returned one branch, [main at 3a09b43](https://github.com/djbu3/Compress/tree/3a09b432b104177544d4ddad5dd321b6508f1110), and two commits, the other being `9c129cfba3fad9909ed974d9eafbfadc12ebc8b6`. The recursive tree contained 21 entries. No AGENTS.md, historical experiment directory, configured model provider, LoCoMo runner or saved empirical campaign appeared in the tree. The run uses an isolated workspace. No original project files or branches were changed.

The [existing kernel](https://github.com/djbu3/Compress/blob/3a09b432b104177544d4ddad5dd321b6508f1110/src/compress_memory/core.py) provides finite-pool LP pricing, integer set cover and a budgeted verification loop. It requires external grounding, binds semantic judgments to the evidence context and checks the complete JSONL serialization under its own format. Its guarantee concerns the supplied matrix. The latest protocol imposes an additional one-wave limit and a distinct lossy policy. We used the unchanged kernel locally in `reference/core.py` to cross-check all 18 teaching instances. Its Git blob is `1d088aab6f601af624298ddf0a33d53cec3e7fd1` and SHA256 is `730a27a7f3cd052c215da4260898cfe20a76ff83e6555c34f31d33c2b34c745b`.

## Historical evidence and exposure

The full `handoff.md` matches SHA256 `d54896f6aa9a2916f747da0e1307c0283b6545f58042694e9d93a76347d66ffd`. It explicitly reproduces the companion launch assignment in §14. No separate companion was found in the locations checked. H2, `memory_consolidation_research.md`, was present in Windows Downloads with SHA256 `aa5bcf16ec8bf7b94fbe6a3c3b13ec1a37f9e76d311f4712f58239218bfbe94f`. Its Appendix C reproduces a prior summary and source material from sessions 1–3 of Caroline and Melanie, **conv-26**. This is additional development exposure alongside Maria and John, **conv-41**. Use the complete exposure and split manifests for retrospective status.

H1, `Notes_261211_192416.txt`, and the old `2026-12-11_memory_infoloss_e01` project were absent from the GitHub tree and local locations checked. The supplied private ChatGPT Library link is not a filesystem path. The connector offers Page-linked reference search, with no general Library-file fetch for an arbitrary file ID. A Google Drive metadata search also returned no matching file. For E01–E03 the supplied handoff §2 is secondary evidence. It reports that E01 used 4,863 text tokens and 17,871 serialized tokens, with semantic preservation unfinished. E02.1 reconciled inconsistent duplicate judgments. The selected M1 used 553 tokens, while the separately optimized variant used 495. In E03.0 the serialized direct method reportedly retained 77/77 at 2,193 tokens, while the adaptive dual arm retained 76/77 at 2,249 tokens. The campaign reportedly used 645 construction-verification requests and 76 evaluation requests. E03.1 was proposed. Those figures were never used as fresh measurements, a paired baseline, or evidence of an actual runtime speedup here.

## Executed checks

The literal appendix in `validate_toy_lp.py` and the independent upstream-kernel adapter in `validate_reference.py` each passed all 18 objectives. The adapter expresses costs in half-units to preserve the 0.5 example under an integer-only interface. SciPy selected AB and BC at the tied 20-unit integer optimum in the three-pair example. The supplied table selected AB and AC at the same objective. The extra ABC column improved the MIP from 20 to 16 despite positive reduced cost. A negative reduced cost in the degeneracy example left the LP value unchanged. The kernel also rejected an uncovered target and a tampered record cost, kept the eligible fallback when the oracle returned UNKNOWN, counted the attempted query, avoided a repeated attempt and charged the header. These tests measure optimization and handling of supplied labels. See `toy.log` and `toy_lp_validation.json`.

## Independent pilot reference

I authored the targets in `ledger/pilot_sources.tsv` directly from the official chronological dialogue, without showing the annotation process any questions, references, or construction outputs. Each row starts with session and turn numbers, then flags, then the standalone target. Fields use whitespace up to the first two field boundaries. The export script validates all listed turn IDs against `inputs/conv-41.json`. The cited turn texts in that file, in source-ID order, serve as the exact evidence spans. Event times use explicit statements or calendar arithmetic with the supplied date. Week-level expressions retain their original granularity. Stable observations exclude conversational filler, repeated encouragement, unasserted inferences, and external captions. This is a manually authored AI-agent reference panel. It is neither human annotation nor exhaustive ground truth. No pricing, construction or online verification should access this directory.

The frozen pilot reference has 27/43/33 targets from sessions 1/2/3 and SHA256 `8b9fc44e3798abd67c8ea01941d6184d792d866caf96924d538b090d7c535917`. All 103 have source references. Flags mark selected difficulties. The actor is explicit in each target. Additional `ledger/challenge.json` entries test each failure mode in §9.9. Sixteen use development dialogue. The seventeenth separately reproduces the provided synthetic employment example. A candidate passes when its complete text is grounded and all listed targets are entailed. Missing header context counts as unsafe. Cases with extra claims may still entail all listed targets. These labels are diagnostic, outside the natural-candidate and QA estimates.

## Reproduction and discovery calls

The GitHub connector calls used these paths and parameters. The kernel was saved verbatim, preserving its trailing newline, and hash-checked.

```text
github_fetch(url="https://api.github.com/repos/djbu3/Compress/branches")
github_fetch(url="https://api.github.com/repos/djbu3/Compress/git/trees/3a09b432b104177544d4ddad5dd321b6508f1110?recursive=1")
github_fetch(url="https://api.github.com/repos/djbu3/Compress/commits?per_page=30")
github_fetch_file(repository_full_name="djbu3/Compress", ref="3a09b432b104177544d4ddad5dd321b6508f1110", path=path)
path in ["README.md","docs/algorithm.md","pyproject.toml","src/compress_memory/core.py",".gitignore"]
google_drive_search(special_filter_query_str="trashed = false and (name contains 'Notes_261211' or name contains 'Astra_Execution' or name contains 'memory_infoloss')",best_effort_fetch=false)
```

The discovery searches and executed validation commands are below. Paths are relative to the isolated workspace.

```bash
cd ~/locomo_compaction
find "/mnt/c/Users/Seok-Joo Kwak/Documents" "/mnt/c/Users/Seok-Joo Kwak/Desktop" "/mnt/c/Users/Seok-Joo Kwak/Downloads" -maxdepth 6 \( -name Astra_Execution_Prompt.md -o -iname compress -o -name Notes_261211_192416.txt -o -name memory_consolidation_research.md \)
find "/mnt/c/Users/Seok-Joo Kwak/source" "/mnt/c/Users/Seok-Joo Kwak/OneDrive" -maxdepth 6 \( -name Astra_Execution_Prompt.md -o -iname compress -o -name Notes_261211_192416.txt -o -name memory_consolidation_research.md -o -name 2026-12-11_memory_infoloss_e01 \)
find /home/seokjoo -xdev \( -name .cache -o -name .codex -o -name .git -o -name .venv -o -name site-packages -o -name node_modules \) -prune -o \( -name Astra_Execution_Prompt.md -o -iname compress -o -name Notes_261211_192416.txt -o -name memory_consolidation_research.md -o -name 2026-12-11_memory_infoloss_e01 \) -print
git hash-object reference/core.py
awk '/^## 16\./{a=1} a&&/^```python$/{b=1; next} b&&/^```$/{exit} b' handoff.md > validate_toy_lp.py
/home/seokjoo/jee-discovery/.venv/bin/python -B validate_toy_lp.py > toy.log && /home/seokjoo/jee-discovery/.venv/bin/python -B validate_reference.py >> toy.log
sha256sum handoff.md reference/core.py validate_toy_lp.py validate_reference.py toy_lp_validation.json "/mnt/c/Users/Seok-Joo Kwak/Downloads/memory_consolidation_research.md"
python3 ledger/build_pilot.py && sha256sum ledger/conv-41-pilot.json
python3 ledger/build_challenge.py && sha256sum ledger/challenge.json
```

## Deterministic signature diagnostics

`signatures.py` derives candidate features from stored text without reading the supplied fact IDs, tags, online labels or comparison data. V1 requires all named, numeric and calendar anchors. Empty anchor sets return a null recall and no match. V2 splits the text into clauses, compares names in order, and checks time, modality, polarity, numbers, a heuristic lexical predicate and argument overlap. Its conflict and unknown outputs are heuristic. Neither method can verify whether all extra claims are supported by source evidence.

The 16 development transformations contain 12 unsafe examples, including omissions, and four fully grounded examples covering all required targets. V1 accepted seven of the 12 unsafe examples, giving seven unsafe acceptances among ten accepted examples. V1 rejected one of four valid examples. V2 accepted one unsafe example among three accepted and rejected two of four valid examples. It missed an unsupported national title and lost a valid paraphrase and a valid header-relative date. For the separate, synthetic employment example V1 accepted the invented continuity and V2 rejected it. Challenge authorship and parser development involved the same agent, so this is a diagnostic test with known failure modes. Use independently audited natural candidates to estimate deployment performance.

```bash
cd ~/locomo_compaction
.venv/bin/python audit_challenge.py > challenge.log && cat challenge.csv && cat challenge.log
```

See `challenge_results.json` for per-clause diagnostics, timings and hashes, `challenge.csv` for decisions and `challenge.log` for raw denominators. This diagnostic generated no model requests.
