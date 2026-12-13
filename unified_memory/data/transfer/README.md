# Transfer panel · Taskmaster-2

## Source and license

All 18 conversations are excerpts from [Taskmaster-2, TM-2-2020](https://github.com/google-research-datasets/Taskmaster/tree/d92cb6af3005f1dc09c39e75e7daf4a04905e00b/TM-2-2020) by Bill Byrne, Karthik Krishnamoorthi, Saravanan Ganesh, Amit Dubey, Kyu-Young Kim and Andy Cedilnik of Google LLC. The [authors’ release notice and data collection description](https://github.com/google-research-datasets/Taskmaster/blob/d92cb6af3005f1dc09c39e75e7daf4a04905e00b/TM-2-2020/README.md) make these data available under the [Creative Commons Attribution 4.0 International license](https://creativecommons.org/licenses/by/4.0/). The release consists of Wizard of Oz dialogues. A crowd worker spoke to a human operator who typed replies delivered through text-to-speech. The transcripts were subject to source-side corrections.

We selected complete conversations, retained original utterance text and order, added speaker labels and assigned local identifiers. We excluded source annotations from the memory inputs. The questions and initial evidence keys are independent AI-authored additions. The original authors have not endorsed the additions. Each row of [source.csv](source.csv) identifies the domain file, zero-based source index, original identifier and turn count.

## Design

The panel comprises 357 turns from six flight searches, six hotel searches, three music searches and three sports discussions. These domains differ from the Taskmaster-1 tasks. No new human interaction occurred. A cue screen restricted candidate dialogues to 14–26 turns and fewer than 260 words with speaker markers. Coarse filters excluded sensitive-looking contact details, and the screen favored multiple words suggesting change, alternatives or sequencing. The curator inspected a shortlist and selected the frozen rows for changing preferences, interleaved alternatives, retrieval of names and temporal contrast. The examples are enriched for these properties. The score should not be read as population prevalence. The dialogues are scenario-based, short, public and potentially encountered during model pretraining.

The 36 questions concern **what was said**. Some statements in the source may be factually mistaken. There are 10 direct fact probes, 12 temporal probes and 14 relational probes joining evidence across turns. Two probes share each independent source conversation. Each is a separate continuation after that history. Neither probe becomes part of the other's prefix. No question or evidence label was consulted during memory construction. The panel does not test real user clarification or execution of a booking.

[histories.json](histories.json) is the only writer input from this panel. [test.json](test.json) is evaluator data. At query time, only the incoming turn is needed. Each path indexes prior utterances from zero. Multiple paths indicate alternative evidence. Initial paths are a curator's explicit justification. Other sufficient wording or inferences may exist. An evidence set does not grant the model an address. A correct value alone need not identify the right historical event. The keys are designed to test memory and the separate evidence audit remains important. In particular, t11y tests the actual choice despite a stated budget and t18x requires the corrected score. Some temporal probes concern a report about a relative date in a single utterance. Temporal membership alone does not guarantee multi-hop difficulty.

## Reproduction

Run from this directory with Bash, curl, sha256sum and Python 3. The cache defaults to ~/.cache/transfer10 and can be changed using TM2_CACHE. The cache is unnecessary for replay with the supplied files. The optional last line regenerates the candidate shortlist, which was inspected by the curator. Do not distribute that shortlist as reviewed panel data.

```bash
bash fetch.sh
python3 -B extract.py
python3 -B annotate.py
python3 -B sample.py > "${TM2_CACHE:-$HOME/.cache/transfer10}/candidates"
```

The exact selections and separately authored labels are frozen in the two scripts. The scripts check that the stored text is unchanged. The raw source hashes are in [tm2.sha256](tm2.sha256). The SHA-256 digest of histories.json is a10c15a762a22f3a9e88b654eb8b2648766f0a5bdab1d31f1ead16a0b77a97bf.
