# Retrieval reference review B

A single Codex agent authored the text reference sets manually in the order 48, 47 and 49. The materials used for this task were the six conversation-specific JSON files under `~/locomo_compaction/inputs` and `~/locomo_compaction/offline`, plus the agent's own files here. I read all 625 questions with their supplied answers or adversarial foils and citations and inspected 1,879 turns across 86 sessions. I did not open generated memories, predictions, retrieval results, other reviewers' assignments or image captions during this task. I had already reviewed masked outputs for 47 and 48 in a separate earlier evaluation. The present annotations therefore have procedural separation from retrieval outcomes but no guarantee against prior familiarity. I made no inference endpoint, Spark or web calls. The Codex session's own token cost was unavailable.

Question IDs are zero-based. Each positive atom carries one or more dialogue IDs. All atoms separated by a single bar are needed for that route. A double bar separates alternatives. Open-inference items identify dialogue premises and can involve highly uncertain or nonunique conclusions. These are reference inputs to a diagnostic. They are not generated answers, medical judgments or independent proof that a guess in an upstream answer is correct. For example, 47/0 only describes a bowling remark and exercise plans, and Lake Tahoe in 49/57 does not uniquely identify one state. In 47/64 dates describe when chess was taken up and when a tournament was won. The duration in the benchmark is approximate. In 49/13 the preceding week can cross a month boundary. Plans and reporting dates remain visible where the dialogue supplies only those facts. Some attribution, identity, coarse timing, counts, dates of first occurrence and links between a question and a described event require interpretation. Alternate routes are not necessarily exhaustive. Some compound properties stay together where they characterize a single activity or named object.

I used X for unsupported references, including clearly inconsistent speakers, required image details missing from the dialogue, conflicts with dates, incomplete mandatory lists and cases where a proposed event was treated as completed. N records encode category 5 adversarial propositions for false-support testing, irrespective of how natural or plausible the supplied foil is. A foil may be awkward or ambiguous in the original, such as 48/193. Other annotations can be sensitive to whether an item is worded as a report vs. an event. For 47/141 and 47/142 the October tournament was described shortly after midnight on October 31 as occurring the previous night. The supplied premise keeps that relative time. For 47/88 the report explicitly places organization on the previous calendar day, so the exact-day claim was excluded.

| Conversation | Rows | Positive | X | N | Questions with alternatives | Positive sets | Atoms including repetitions |
|---|---:|---:|---:|---:|---:|---:|---:|
| 48 | 239 | 167 | 24 | 48 | 18 | 194 | 289 |
| 47 | 190 | 136 | 14 | 40 | 9 | 146 | 218 |
| 49 | 196 | 130 | 26 | 40 | 20 | 159 | 256 |
| All | 625 | 433 | 64 | 128 | 47 | 499 | 763 |

The final hand-written files in B use `=qid` to reuse a previously authored set on duplicated questions. The expansion step sorts and resolves those aliases. Syntax, ID bounds, class and row coverage are mechanically checked. The initial reading and subsequent review establish meaning by judgment. Upstream evidence IDs can point to only a prompt, to a different speaker, or to several IDs accidentally joined into one string. I used other supporting dialogue IDs where appropriate and rechecked cases without an exact citation overlap. Source and result SHA-256 hashes are in `audit.log`.

## Commands

From a working copy with the six conversation-specific files at the locations above, replay the final reference files in a separate copy of the refs directory. The commands after viewing the packets encode final manual judgments. No generative model is called.

```bash
cd ~/locomo_retrieval/refs
python3 B/view.py 48 q0-80
python3 B/view.py 48 q81-238
python3 B/view.py 48 s1-7
python3 B/view.py 48 s8-15
python3 B/view.py 48 s16-23
python3 B/view.py 48 s24-30
python3 B/expand.py 48
python3 B/view.py 48 check
python3 B/view.py 47 q0-190
python3 B/view.py 47 s1-10
python3 B/view.py 47 s11-20
python3 B/view.py 47 s21-31
python3 B/expand.py 47
python3 B/view.py 47 check
python3 B/view.py 49 q0-196
python3 B/view.py 49 s1-8
python3 B/view.py 49 s9-17
python3 B/view.py 49 s18-25
python3 B/expand.py 49
python3 B/view.py 49 check
python3 -B B/audit.py | tee B/audit.log
python3 -B B/check_offset.py
```

The speaker display initially showed one letter for 48, then two to distinguish John and James. The final helper displays two throughout. The original unexpanded manual batches and wording corrections were consolidated in the three .src files. Run only the final two commands to check a saved copy without overwriting reference decisions. Drop the tee to leave the log unchanged.
