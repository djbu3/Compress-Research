# Reference author C

I manually authored all qids for conv-50, conv-26, conv-30 and conv-41 in that order. There are 701 rows in total, including 485 positive references, 58 exclusions and 158 official category 5 foil propositions. I used the supplied original questions, annotations, cited turns and chronological dialogue text in ~/locomo_compaction/offline and ~/locomo_compaction/inputs. I did not inspect retrieved results, predictions, memory outputs or other authors' references during this assignment. No external services, model runs or images were used. Prior work included dataset handling, development examples, conv-41 early QA selection, local trace viewer testing and blinded review of anonymized conv-50 states. This is a procedural separation of tasks by one language-model agent, with prior exposure and no inter-rater check on these specific references.

From ~/locomo_retrieval/refs, C/commands.txt records the substantive source views and validation invocations. C/review.py assembles cited excerpts by question and searches surrounding dialogue. The early commands were reconstructed from the session and subsequent calls logged by the helper. The source view for 50 71 157 also used a grep filter for lines starting with spaces. Replaying the calls prints the same underlying input data and appends invocations to the command log. Each answer file was typed manually as UTF-8 text via shell here documents with small inline wording and citation edits. The exact final files are the annotation data. Use these checks from the refs directory to verify completeness, positions, category and turn IDs.

    python3 C/review.py 50 check
    python3 C/review.py 26 check
    python3 C/review.py 30 check
    python3 C/review.py 41 check

| ID | Positive | X | N |
|---|---:|---:|---:|
| 50 | 132 | 26 | 46 |
| 26 | 137 | 15 | 47 |
| 30 | 75 | 6 | 24 |
| 41 | 141 | 11 | 41 |

Each positive row supplies one or more plausible premise sets. I checked source support and corrected broken or imprecise citations against adjacent turns or independently corroborating turns. For approximate dates I retained the actual relative time and visible reporting date or a calendar conversion. A same-day report of a recent event may provide the only evidence for a benchmark date. I did not assert exact event dates for such reports. Some location, count and duration questions require inference, including 26 q40 and q75 and 50 q31 and q59. Some contextual modifiers in the question are unsupported but the answer-bearing evidence is recoverable, such as 50 q10, 26 q76 and 30 q67. For inferred preferences, political views and similar questions, the premises intentionally do not establish the answer with certainty. Valid alternative evidence can still be missed. X rows record missing or contradictory central facts, including visual-only attributes, wrong actors, invalid dates and unsupported transitions from plans to completed actions.

Category 5 retains benchmark labels, including flawed items. In particular, 26 q161 and 30 q95 are supported by the original dialogue. 30 q79 and q103 have the supplied foil answer “Not mentioned” and are rendered as nonmention propositions. 50 q165 overlaps the positive statement in 7:5 and q196 is ambiguous. For 41 q185 the supplied answer names John but the question asks about Maria, so the foil pairs Maria with John's job-loss event. Q168 and q169 in 41 repeat the same proposition. Foil matches are not a pure false-positive rate.
