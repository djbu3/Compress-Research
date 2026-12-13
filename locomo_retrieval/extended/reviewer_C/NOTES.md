# Reviewer C · Extended offline support review

One Codex agent read all 671 local claims and all six numbered memories for each of three conversations. The reading and initial checks ran from about 03:39:34 to 03:49:41 UTC on 13 December 2026 by the local clock, roughly ten minutes including annotation and validation. This is agent review time. It gives no estimate of human annotation time or inference latency.

| Conversation | Claims | Numbered memory records | Decisions | Supported | Explicit conflict | No marked span | Evidence groups |
|---|---:|---:|---:|---:|---:|---:|---:|
| 47 | 220 | 1,463 | 1,320 | 432 | 9 | 879 | 577 |
| 48 | 263 | 1,440 | 1,578 | 585 | 8 | 985 | 851 |
| 44 | 188 | 1,451 | 1,128 | 465 | 6 | 657 | 878 |
| Total | 671 | 4,354 | 4,026 | 1,482 | 23 | 2,521 | 2,306 |

The reading used only the assigned extended packets and the local working sheets here. I did not open any method keys, system predictions, rankings, QA, transcripts outside the packets or another reviewer's annotations. I did not run any additional model or network calls. I had reviewed different claims on the same 47 and 48 histories for the initial sample and previously handled dataset preparation in this project. I preserved the initial sample files. Memory length, text style and raw dialogue are readily visible, so a reader may infer some memory types. The labels are one agent's judgments. They should not be treated as an independent human standard or as estimates of inter-rater agreement.

## Reading decisions

- I treated each memory separately. I recorded local evidence line numbers for each sufficiently specific claim, allowing co-reference and paraphrase. I combined records for e.g. an unnamed response with the question that identifies the subject. When the text breaks across lines without repeating the speaker, I included the identifying line too, as in 48 F, claim 198, lines 474 and 475.
- I treated date headers as report dates. I resolved relative expressions from the available dates. Hearing that a past event happened generally establishes a latest possible date. A particular event day needs more evidence. For coarse timing, current or very recent events and events bounded by dated changes of state can support a month. I did not infer precise dates from a report of a past event alone. For example the explicit date in 48 C, line 42 conflicts with claim 37. A bare report on a given day would not itself show the event occurred on that day.
- A different actor, an omitted property, or evidence about another event does not by itself negate a claim. I marked conflicts where the same assertion is directly incompatible, such as the garden giving peace versus anxiety in 48 or outdoor activities described as indoor in 44. This produces relatively few negative spans. An unmarked claim can still be false in the wider world.
- I looked for alternative minimal spans and reviewed difficult same-name, timing and ownership cases. The biggest residual uncertainties concern months implied by words like “recently,” implied ownership or activity partners, approximate durations, broad affect words, and distinguishing a suggestion or plan from use. Some overlaps and valid alternatives may be missing. In particular, repeated paraphrases of a general sentiment can admit many combinations. No automated lexical similarity rule was used for judgments.

## Reproduction

Run from the project root. The view helper displays numbered records with repeated date headers collapsed and a speaker legend for each section. It does not omit any record in the requested ranges. The command log lists the packet reads and builds. The working sheets named by conversation number and memory letter were manually written and revised in the shell with here-documents and inline text edits. They contain the final hand-entered decisions. The build function sorts those decisions by local claim ID and writes the six output lines. The command log captures data reads and processing commands, not keystrokes or every draft edit.

```sh
python3 extended/reviewer_C/view.py 47 build
python3 extended/reviewer_C/view.py 48 build
python3 extended/reviewer_C/view.py 44 build
python3 extend.py validate conv-47 conv-48 conv-44
python3 extended/reviewer_C/audit.py
```

The audit compares viewed ranges to packet lengths, counts support and conflict annotations, and flags duplicate and subset-redundant line groups. The complete packet coverage check and validator passed. These checks verify bookkeeping only.
