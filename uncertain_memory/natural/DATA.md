# Fresh parent–child examples from FewRel

## What the sample can test

Each of 72 English Wikipedia sentences comes from the publicly labeled [FewRel release](https://github.com/thunlp/FewRel/tree/278a2315d2138810a379cd8d5718914dc56e2582/data) used in Study 7. The row identifiers, marked entities, pairs, original sentences and masked sentences are disjoint from the 288 examples scored there. These examples remain within the same corpus and may share phrasing, unmarked people or background information. Pretrained models may have seen public source material. The original [FewRel research](https://aclanthology.org/D18-1514/) concerns few-shot classification. This evaluation uses only its released train and validation texts as a diagnostic for orienting two marked participants in a parent–child relationship.

The target is the child followed by the parent. Marking both participants simplifies the problem. Neither type diversity nor unconstrained detection, temporal scope, modality, or ongoing memory revisions can be inferred from direction accuracy here. Some source annotations may need context outside the visible sentence. The checks below verify the labeling process. They cannot establish whether the sentence itself entails the relation. A blind semantic review should distinguish direct support, indirect inference and insufficient evidence. Keep original source labels and all 72 sample members available for comparison.

## Reproduction

Run from the Study 8 directory with the neighboring Study 7 directory in place. These commands use the existing local cache, require no model and make no external calls.

```bash
./run natural/sample.py
./run natural/verify_data.py
```

The default cache is `$HOME/.cache/learned_structures/fewrel`. Set `FEWREL_CACHE` to a directory containing train_wiki.json and val_wiki.json to change it. The [prior fetch script](../../learned_structures/transfer/fetch.sh) documents how to obtain the exact public release if needed. [Source checksums](../../learned_structures/transfer/source.sha256) and the [Study 7 panel checksum](../../learned_structures/transfer/panel.sha256) are enforced before sampling. The generator checks any existing output byte for byte and refuses replacement on a mismatch.

1. Reproduce the prior sample with the Study 7 [transfer module](../../learned_structures/transfer/fewrel.py). Apply its requirements for disjoint single contiguous mentions, distinct participant IDs and no source @ marker. This gives 2,038 eligible rows before exclusions across the three PIDs.
2. Represent each source as split/PID/zero-based-index. Sort ascending by SHA-256 of the UTF-8 concatenation of `uncertain-8-sample-v1/` and that identifier. Exclude participant overlap with any old or already selected pair, including individual IDs. Also exclude matching raw and masked text after whitespace normalization and case folding. Masking replaces each target with @. Reject any remaining occurrence of either replacement name as a separate word.
3. Take the first 12 remaining per PID and child position. The six cells yield 36 children first and 36 second. All 144 marked participant IDs are unique. First-mention guessing scores exactly 50% on the full set. Changing the sample after reading can break the balance.
4. Independently order the selected records by SHA-256 of `uncertain-8-permute-v1/` plus the source identifier, then assign n01 through n72. Substitute @Nora for the first mention and @Owen for the second. The names are fixed by position, independently of the labels. Other tokens and their order are unchanged, including gendered pronouns and historical references. The substitutions can introduce conflict with those clues. This single rendering does not test renaming robustness.

| Source PID | Split | Ordered target | Child first | Child second |
|---|---|---|---:|---:|
| P22 father | train_wiki | Head → tail | 12 | 12 |
| P25 mother | val_wiki | Head → tail | 12 | 12 |
| P40 child | val_wiki | Tail → head | 12 | 12 |

## Isolation and structural checks

Only the text field in blind.json belongs in the model input. The ID is a join key for scoring. Keep key.json separate from the reviewer and the system under test. Its first_child field is 1 for @Nora as child and 0 for @Owen as child. [Overlap counts and output digests](overlap.json) are available for verification. Treat the original sentence as the statistical unit when comparing systems, pairing results by ID and stratifying by source PID and position for a balanced resample.

The independent [structural check](verify_data.py) extracts the 288 previous identifiers from actual archived predictions. It requires one or more old transfer trace files. All 11 old trace files on the original host identified the same 288 sources. The check then re-derives the labels from the original span indices without importing either sampling module. Every new row passed exact sentence reconstruction, label orientation, balancing and the five overlap checks. A second invocation of the sampling command reproduced byte-identical files. No inference was run in either data check.

## Additional confirmation set

After the initial 72 were drawn, [confirm.py](confirm.py) selected an additional 48 original sentences (c01 through c48) from the same public release. It excludes all 360 previous source keys, unordered pairs, original and masked texts, and every marked entity. This uses the same deterministic sampling rules as the first selection, with eight examples per cell and new hash prefixes `uncertain-8-confirm-sample-v1/` and `uncertain-8-confirm-permute-v1/`. See [confirmation digests](confirm_overlap.json). The first sample's key digest is required before selection. The 96 newly marked participants have unique IDs. These examples are fresh within this project and represent a second draw from the same task and domain. The first language panel and its original membership stay fixed.

```bash
./run natural/confirm.py
./run natural/verify_data.py --confirm
```

Only confirm.json text should enter an evaluation model. The separate confirm_key.json holds the reference information for grading. All five disjointness tests, the original-token reconstruction and the six cells passed the source-index check independently of either sampler. Both invocations of the confirmation sampler returned identical file digests. The example count in this supplement is additional to the original 264 predictions in the first language run.
