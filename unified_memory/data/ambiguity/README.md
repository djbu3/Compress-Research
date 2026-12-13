# Matched ambiguity probes

## Origin

The source is the [Taskmaster-1 self-dialogue file](https://github.com/google-research-datasets/Taskmaster/tree/d92cb6af3005f1dc09c39e75e7daf4a04905e00b/TM-1-2019), by Bill Byrne, Karthik Krishnamoorthi, Chinnadhurai Sankar, Arvind Neelakantan, Amit Dubey, Kyu-Young Kim and Andy Cedilnik of Google LLC, released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) according to the [dataset notice](https://github.com/google-research-datasets/Taskmaster/blob/d92cb6af3005f1dc09c39e75e7daf4a04905e00b/TM-1-2019/README.md). Each history is a human-authored service scenario in which a single worker wrote both roles. We selected a contiguous excerpt of the utterances, added speaker prefixes, omitted other fields and assigned an opaque ID. The text including misspellings is unchanged. No later turn enters the history. Rows and turn offsets in provenance.csv are zero-based, with exclusive end offsets.

## Why these examples

We searched even-numbered source rows outside Study 9 for evidence of two similar items. The lexical shortlist yielded 37 coffee, 142 pizza, 90 movie, 115 restaurant and 42 auto dialogues. A research agent read candidates and selected 16 histories of 12–22 turns, 268 turns in total. Four involve coffee orders, eight pizza orders, two films and two restaurants. Each contains two distinct alternatives with at least one shared attribute. Several include changing orders or reordering options during a readback. This deliberately enriched sample measures behavior when ambiguity matters. It cannot estimate the prevalence of such situations. The source is public, so exposure during model pretraining is unknown.

An independent AI author wrote the queries, clarifications and first evidence labels from the histories. The incoming turns are **constructed**. Each pair starts from identical history. Run the x and y probes separately, with no state transferred between them. The x utterance requests a specific change but leaves two viable targets. An appropriate response is to seek clarification. The new value alone does not license an immediate update. The y utterance includes a distinguishing detail, usually an attribute, occasion, relative order or link to a prior revision. The x clarification is a separately worded expression of that detail for a hypothetical cooperative user. The target value is not in either request or the clarification. The first ambiguous request has no unique answer. Its recorded target and paths are for the **post-clarification** action only. The other field is an alternative, never an instruction or list of options supplied to a model.

Each path is an unordered set of zero-based history positions that jointly identifies the intended old value given the distinguishing clue. Paths include explicit alternative readbacks where useful. The enumeration cannot guarantee every possible interpretation or evidence set. For a08 the original order uses “medium” and the summary shortens this to “med.” For a10 the customer says “ice green tropical tea” and the assistant reads it back as “ice tropical green tea.” In a15 normalize the abbreviated punctuation of the time. Recency preferences can make one alternative more salient, especially in later multi-turn excerpts. Distinguish a guess based on salience from a supported unique target. Clarification costs here assume a single cooperative reply. User willingness, real interactions and consequences of failed orders were not observed.

## Replay

The default input is the same Taskmaster-1 cache as Study 9. Set TM1_CACHE for a different data directory. The frozen outputs are checked byte for byte if present. The optional shortlist step uses the original default cache location and prints candidate excerpts for local inspection.

```bash
python3 -B author.py
python3 -B build.py
```

The expected SHA-256 of histories.json is 26abbdba494fab5d4aec1f7447642a848bebaac581cdaf0ca46773208d7ff307. For test.json it is bcdae7db10d8017b2cade80f62a8b65dc6620ea512c439521c38e1d1e2ad5f3b.
