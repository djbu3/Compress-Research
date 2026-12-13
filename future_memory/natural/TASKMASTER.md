# Taskmaster-1 reference panel

## Source and attribution

The [pinned Taskmaster-1 release](https://github.com/google-research-datasets/Taskmaster/tree/d92cb6af3005f1dc09c39e75e7daf4a04905e00b/TM-1-2019) credits Bill Byrne, Karthik Krishnamoorthi, Chinnadhurai Sankar, Arvind Neelakantan, Amit Dubey, Kyu-Young Kim and Andy Cedilnik of Google LLC. The [dataset notice](https://github.com/google-research-datasets/Taskmaster/blob/d92cb6af3005f1dc09c39e75e7daf4a04905e00b/TM-1-2019/README.md) licenses their work under [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/). We excerpted contiguous turns, added speaker prefixes, shuffled clips and assigned opaque IDs. Utterance text including transcription errors, typos and spacing is unchanged. The study annotations are our own.

## Selection and scope

The 12 two-person spoken dialogues use a crowd worker and a trained operator. In the other 12 dialogues one crowd worker wrote both roles. All are task scenarios. The 24 clips cover six domains, total 318 turns, and contain at most 14 turns and 198 whitespace-separated words including speaker markers each. These are short, public, human-authored interactions selected afresh for this study. Pretraining exposure is unknown.

An offline cue search over 5,507 spoken and 7,708 written dialogues found candidate windows in 1,971 and 2,679 dialogues respectively. It prioritized repeated revision phrases, applied coarse contact-information filters and shortlisted 12 dialogues per domain and source. A research agent read candidates, chose 24 distinct dialogues for changes of mind, corrections, choices and indirect references, and selected contiguous boundaries to preserve context and avoid contact details. The exact panel is frozen in `dialogues.py`. The selection procedure enriches for explicit revisions. It cannot estimate population frequencies or demonstrate generalization to open-domain, multi-session personal memory.

## Files and blinding

- `blind.json` contains only clip IDs and turns. The SHA-256 digest is `6e6c00d26552641f934a0e8036675e9175044d3355a9a4677c1ac445c8123cde`.
- `provenance.csv` gives file rows and source turn offsets, zero-based with exclusive stop. It belongs outside the model inputs.
- `native.json` gives the curator's initial interpretation of one original user continuation per clip. This is a separate evaluator input. A probe uses only `turns[:at]` for construction and `turns[at]` for the incoming observation. The full clip contains later turns and must never be fed at that step. No source annotation or record address accompanies the observation.
- For the 19 replacement probes the target is the prior value being changed or rejected. For five selection probes it is the earlier option indicated, which can include a request for its name. The incoming turn need not finalize a transaction. Targets are literal excerpts, with alternatives separated by a vertical bar. Each alternative was checked to occur in the prefix. A matching string can refer to another object. For instance d18 discusses almond milk on two drinks. A hit alone cannot establish correct binding or a successful update. The curator is an AI agent, so these initial interpretations need independent review.

## Reproduction

Run in this directory with Bash, curl, sha256sum and Python 3. The optional `TM1_CACHE` variable changes the input cache from `~/.cache/future9`. The download script verifies all hashes. The extractor refuses to overwrite a different frozen panel. The last command optionally reproduces and checks the shortlist.

```bash
bash fetch_dialogues.sh
python3 -B dialogues.py
python3 -B mine_dialogues.py
```
