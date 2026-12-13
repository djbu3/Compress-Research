# Independent review of exclusions and a fixed positive sample

Reviewer A, a Codex assistant, reviewed all 32 excluded questions from conversations 26, 30 and 41. The positive sample adds ten questions each from conversations 26, 30, 41 and 50. Conversation 50 contributes only to the positive sample. All question numbers are zero-based. The frozen reference panel remains unchanged. These findings are a sensitivity check of reference quality and make no claim about method performance.

| Conversation | Clear exclusion | Borderline exclusion | Disagree | Adequate positive | Indirect positive | Sufficiency gap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 26 | 14 | 1 | 0 | 9 | 1 | 0 |
| 30 | 4 | 2 | 0 | 9 | 0 | 1 |
| 41 | 8 | 3 | 0 | 8 | 1 | 1 |
| 50 | — | — | — | 9 | 1 | 0 |
| **Total** | **26** | **6** | **0** | **35** | **3** | **2** |

## Interpretation

I found no unambiguous case for restoring an excluded question under the text-only criterion. A clear exclusion lacks a required answer element or has incompatible wording, dates or attribution. A borderline exclusion is defensible as written, with a specific alternate reading or repair described in [cases.tsv](cases.tsv). The six borderline decisions concern the duration of a setback (26/135), participant names (30/9), inclusive counting of calendar months (30/31), exercise participation (41/47), a malformed reference date (41/48) and the interval between adoptions (41/63). Missing visual details were assessed against the accessible dialogue text only.

The 40 sampled positive reference sets contain grounded premises in context. I assessed answer sufficiency separately. Adequate sets contain the information sought by the question or, for an open inference, relevant personal premises. A positive sample can be adequate while a detail in the question remains uncertain, such as the status of the studio launch in 30/71. I interpreted dates attached to reports as reporting dates and retained plans as plans.

- Three answers rely on an indirect link. In 26/70 the planned transgender conference may be the July LGBTQ conference attended. In 41/18 the inviting colleague may be the same colleague who attended yoga. In 50/57 the October 29 report describes a recent hobby without dating its onset precisely.
- Two more have substantial gaps. In 30/22 a June report establishes that Gina had made the video by then. Development could have occurred earlier. In 41/11 all four names are present, but the evidence does not establish that Maria personally met and helped all four. A looser name-retrieval criterion could accept this second case.

These counts apply to reviewed questions, with ten positives per history and no population weighting. They do not estimate the error rate across the whole benchmark.

## Procedure and independence

I used each selected row of refs/conv-N.txt for its status, original exclusion reason or proposed answer-supporting premises. I read the source QA and cited dialogue from audit/benchmark and audit/source and followed relevant references into nearby exchanges and related mentions. I checked alternative fact paths and used the speaker and session date to resolve ordinary references. A correct premise can have stronger source context than its isolated turn. The notes distinguish such context from materially missing information.

I did not author any of these four histories' QA references. I had prior exposure through source sampling and earlier blinded memory reviews, including pilot, development, and span checks on overlapping histories. I could see the author's reasons during this review. Human replication remains untested. I did not consult system scores, rankings, method keys, predictions or any memory output during this review and did not invoke another model. The local workspace clock showed 2026-12-13 12:56:13–12:58:35 KST through validation, excluding this write-up.

## Reproduction

For each conversation I took all reference rows other than X exclusions and N foils as the positive candidate pool. I sorted by ascending hexadecimal SHA256 of the UTF-8 string `17|positive|conv-N|qid` using decimal N and qid without padding. The first ten hashes per conversation and the complete reviewed X list are recorded in [selection.tsv](selection.tsv).

[commands.txt](commands.txt) records the shell work and manual entries. The procedure below recreates the manifest and evidence packets and checks the saved case list. Validation checks coverage and turn identifiers. The semantic judgments in [cases.tsv](cases.tsv) are manual.

```sh
cd /home/seokjoo/locomo_retrieval
python3 checks/dev_exclusions/read_sample.py manifest
for n in 26 30 41; do python3 checks/dev_exclusions/read_sample.py "$n" X; done
for n in 26 30 41 50; do python3 checks/dev_exclusions/read_sample.py "$n" pos; done
python3 -B checks/dev_exclusions/validate.py
```
