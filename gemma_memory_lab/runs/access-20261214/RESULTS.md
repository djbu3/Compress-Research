# Gemma memory lab results, 14 December 2026

**No checkpoint or answer score was verified.** The live preflight attempted
zero network requests because all five endpoint configurations lacked a URL.
The historical campaign and its export were unavailable. No Gemma inference,
independent judging, model training, or prospective confirmation was performed.
No historical or simulated result contributes to the measurements below.

| Benchmark | Fixed reader | All Gemma 4B | Matched incumbent pairs |
|---|---|---|---|
| LoCoMo | Unscored | Unscored | 0 |
| LongMemEval | Unscored | Unscored | 0 |
| BEAM | Unscored | Unscored | 0 |

The live QA denominators are unknown until the canonical questions are recovered.
The [continuation instructions](NEXT.md) identify missing artifacts and commands.
The [research log](RESEARCH_LOG.md) records failed attempts and selection decisions.

## Offline evidence audit

The measured endpoint is **retrieval of every annotated original turn ID**.
It does not measure answer correctness, factual sufficiency, or whether a brief
will retain the evidence. No generative model participates. The BM25 control is
a new raw-source diagnostic, separate from the historical incumbent.

The raw writer kept each turn and supplied caption as a separate item. The linked
writer additionally recorded same-turn captions, adjacent turns within a session
and source-anchored time annotations. It preserved the original words and made
no inference of supersession. All source IDs and text matched between the raw and
linked LoCoMo and BEAM banks. The linked LME bank matched all 231,575 retained turns
in their original sessions, with none after the question cutoff.

Each query used the question text alone. The raw arm used the lab's 40 positive
BM25 seeds, or all positive hits if fewer. The linked arm kept these seeds and
followed stored links one hop. The size control took the same number of distinct
items by BM25 rank. Zero-score ties were filled in bank order on 12, 17, 6 and 0
queries respectively. Equal cardinality controls for the effect of simply including
more items. It is not a selection objective.

| Panel | All questions | Evaluable sets | Complete raw | Complete size control | Complete linked | Recovered / lost / tied vs size control |
|---|---:|---:|---:|---:|---:|---:|
| LoCoMo dev | 664 | 660 | 359 | 426 | 490 | 90 / 26 / 544 |
| LoCoMo reserved, retrospective | 876 | 871 | 472 | 565 | 646 | 121 / 40 / 710 |
| LongMemEval-S | 500 | 436 | 359 | 374 | 386 | 19 / 7 / 410 |
| BEAM local sample | 20 | 18 | 11 | 11 | 13 | 2 / 0 / 16 |

Counting only observed complete sets over every planned row gives linked
490/664, 646/876, 386/500 and 13/20. Rows without reliable positive labels cannot
be interpreted as retrieval or QA failures. Caption hits do not count as the
corresponding original turn. Positive turn flags can occur even for abstention
variants. No gold text, category, probe rubric or evidence marking enters retrieval.

| Panel | Missing markings | Malformed | Source gap | Linked partial / none among evaluable | Multi-turn raw / size / linked | Multi-turn sets |
|---|---:|---:|---:|---:|---:|---:|
| LoCoMo dev | 2 | 0 | 2 | 85 / 85 | 21 / 39 / 53 | 169 |
| LoCoMo reserved | 2 | 2 | 1 | 122 / 103 | 32 / 65 / 86 | 240 |
| LongMemEval-S | 21 | 0 | 43 | 38 / 12 | 201 / 211 / 217 | 258 |
| BEAM sample | 2 | 0 | 0 | 5 / 0 | 6 / 6 / 8 | 13 |

* LoCoMo used the lab's categories 1–4 for retrospective evaluation, 1,540 of
  1,986 questions. The other 446 were excluded before splitting. Role inputs
  never see the category. Across the two five-history partitions there were
  zero shared normalized full-session texts among 140 and 132 sessions.
  The question-weighted paired difference versus size control was +9.70 pp
  on dev (95% source bootstrap 6.59 to 12.59) and +9.30 pp on the reserved set
  (7.91 to 11.81). Each interval uses only five groups, 2,000 draws, seed 42.
  The [freeze](freeze.json) at commit 262e6f2 matched the reserved computation.
  These histories had prior exposure. Training overlap remains unknown.
* LME had one connected source group, including shared filler. The adapter
  removed 1,475 of 23,867 sessions dated after 76 question timestamps, including
  66 marked sessions. All 43 source gaps had a post-cutoff marking. One history
  became empty. All 500 questions remain represented. Nine of 30 abstention
  variants had at least one marked turn before the cutoff audit.
* The BEAM sample contains one history with 188 turns and 20 probes. Neither LME
  nor BEAM supports a source-group interval here. Neither is a reconstruction of
  the historical campaign. The LME and BEAM panels were entirely developmental.

## What changed after diagnosis

LoCoMo speaker attribution at indexing improved 359 to 379 complete sets at
40 seeds (23 gained, 3 lost). Adding half the strongest neighboring BM25 score
gave 425 (74 gained, 8 lost). After link expansion, the changes versus plain
linking were 12/12 and 18/14 gains/losses respectively. The latter lost one
multi-turn set on net. For LME, speaker attribution tied, and the neighboring
score changed 359 to 360 before expansion (9/8) but 386 to 379 after it (1/8).
BEAM tied for both interventions. Simple linking is the candidate for an answer
test. The extra reranking remains an ablation.

Three development passes of the linked, raw and size-control arms produced
identical per-question hit counts, cardinalities and eligibility on all 1,184
planned rows. These deterministic repeats give no information about model or
judge variance. [Aggregate evidence](aggregates.json) preserves counts and hashes.

## Failure mechanisms and decision

In a stratified review of 16 LoCoMo dev cases with retrieval outcomes hidden,
only five marked sets directly supported the requested substance without additional
binding, completeness, timing or attribution assumptions under a strict reading.
The sample was deliberately balanced across outcomes. It is not representative.
One reply gave a frequency without identifying the activity. The preceding
question helped. In a regression, the event was recovered but the turn anchoring
its date was two turns away. Another marking identified the wrong speaker.
An itinerary mixed a future plan with a later retrospective report.

The raw data contained no legacy profile-update cards. Their false replacement
rate remains unknown. The source-only review arm prevents generated cards from
serving as primary evidence, checks correction targets and can request more
evidence or abstain. Its model decisions are fallible and unmeasured. There are
no brief or answer traces from which to estimate transmission or reader errors.
No evidence supports upgrading a specific role or training a new checkpoint yet.
