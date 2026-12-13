# Fresh revisions from Taskmaster-1

This diagnostic uses 24 original next-user messages, each following a new full prefix of 10–30 turns. There are 428 prefix turns in all. Twelve dialogues are two-person spoken interactions with an operator, twelve are written by one person acting out both roles. Domains comprise pizza (7), restaurants (5), rides (5), movies (5) and coffee (2). Every incoming message comes from the corpus. Only the study labels were added by an AI curator.

## Attribution

Bill Byrne, Karthik Krishnamoorthi, Chinnadhurai Sankar, Arvind Neelakantan, Amit Dubey, Kyu-Young Kim and Andy Cedilnik of Google LLC released this [Taskmaster-1 data](https://github.com/google-research-datasets/Taskmaster/tree/d92cb6af3005f1dc09c39e75e7daf4a04905e00b/TM-1-2019) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the [original notice and paper attribution](https://github.com/google-research-datasets/Taskmaster/blob/d92cb6af3005f1dc09c39e75e7daf4a04905e00b/TM-1-2019/README.md). We extracted contiguous prefixes and one user continuation per dialogue, prepended speaker labels, assigned study IDs and annotated the revisions. Original spelling, whitespace, transcription errors and any original “(deleted)” markers are retained.

## Selection and boundaries

The pinned files contain 5,507 spoken and 7,708 written dialogues. We excluded every Study 9 conversation ID from the beginning. The final written panel uses odd zero-based input indices so it cannot overlap a separate even-index panel. An initial exploratory search viewed some incoming utterance candidates at even indices before this partition was set. None were used here.

An offline lexical screen searched for changes of mind, prioritized longer prefixes and several correction cues, and filtered common contact and address patterns. The final eligible pool contained 256 spoken and 612 written candidate turn locations. The curator read examples from up to 28 top-scoring locations per source and topic and selected a fixed panel with identifiable prior and replacement values. Some candidates were requests for additions or first choices, rather than revisions, and were skipped. The scripts verify source identity, panel membership and selection ranks. The shortlist does not uniquely determine the 24 editorial choices. No results from evaluated systems informed selection.

Use **histories.json** as the only construction text. Supply **turn** from test.json at operation time. Withhold all other test fields, annotations, ID mappings, source offsets and the excluded-ID list from tested readers and writers. The original source and annotations must be evaluator-only. The single operation asks for the change requested by the user, not whether a booking service completed that change.

The files contain 36 proposed sufficient paths, including alternatives for eleven items. Each path uses zero-based turn indices and supports the prior value given the incoming user message. It need not fully document why the change was requested. A single confirmation can identify a prior value even if other turns establish the broader transaction. Some alternatives can be missing. Agreement with an indexed path alone does not establish semantic correctness.

- In n05 the immediate dispatch is expressed as ordering now and an expected three-minute wait. Either is a cue for the earlier schedule. The wait time is not itself an appointment.
- In n08 the requested headcount changes to four. Two more people's actual attendance remains uncertain.
- In n12 the earlier service is regular Uber, described as Uber X. The new provider is Lyft. No new vehicle class was specified.
- In n15 and n16 more than one time has been discussed. Use the most recent relevant appointment or restaurant.
- The chosen panel is enriched for changes with short values. The original messages are public, task-based and potentially exposed during model pretraining. This sample makes no estimate of natural ambiguity prevalence or long-term transfer.

## Reproduction

Run from this directory. The first command is local-only. The following commands require the pinned Taskmaster-1 files in TM1_CACHE (default ~/.cache/future9). The Bash script fetches missing files and verifies SHA-256. The builder checks that existing outputs match the source byte for byte.

```bash
python3 -B validate.py
bash fetch_dialogues.sh
python3 -B build.py
python3 -B screen.py
```

The optional command `python3 -B inspectclips.py woz 1581:30` shows the first example at its original location. Keep source display separate from inference.
