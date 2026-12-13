# Fixed review of positive personal-evidence references

I read 30 preselected question references from another Codex reviewer after freezing my assigned memory labels. Between 03:58:32 and 04:00:13 UTC on 13 December 2026 I checked each against the benchmark and original text, including nearby turns and follow-up checks for ambiguous claims. This was a single unmetered Codex reading. I had previously seen all three histories through the separate memory review, including abbreviated versions of claims, but had not authored these references. I made no changes to reference files or memory labels.

After removing X and N rows, I used the first ten ascending SHA256 hex digests of the UTF-8 string `17|positive|conv-N|qid` per conversation, with ordinary unpadded decimal history and zero-based question numbers. The sample is in `sample.tsv`. The review unit is a question. I checked whether at least one sufficient path in the dialogue supported the needed personal evidence, permitting context and common coreference. For a compound claim I read the cited evidence together. Some fragments need a nearby turn to name the subject. I recorded these limitations in `judgments.tsv`.

| History | Eligible | Direct | Open inference | Proxy only |
|---|---:|---:|---:|---:|
| 42 | 175 | 8 | 0 | 2 |
| 43 | 153 | 8 | 2 | 0 |
| 44 | 108 | 5 | 1 | 4 |
| Total | 436 | 21 | 3 | 6 |

Direct means the dialogue supplies the needed information given the question. The three open-inference references correctly capture personal premises but depend on other knowledge or a suggestion. The six proxies capture useful clues with weaker implications than the exact wording of the question. All 30 have some defensible personal evidence. This does not establish that every alternative set is sufficient, or that all sample questions have fully supported answers.

The largest gaps were 42 q151, where Nate's post-win weekend plan lacks a stated celebration motive, 44 q34, where adoption announcement months substitute for event dates, and 44 q58, where an intent to order dinner leaves consumption unknown. The other proxies involve an upcoming weekend, an intended meeting frequency and an ambiguous Saturday. For 43 q32 the question already supplies much of the personal premise. These distinctions matter when interpreting evidence retention as QA usefulness. This small, equally allocated sample provides limited evidence about unsampled questions.

Run from the retrieval project root. The display marks reference turns with an asterisk and upstream evidence with a plus sign. With no arguments it lists all thirty cases and cited rows. Optional arguments select a history, neighboring-turn radius and specific sampled IDs. The validator confirms sample membership and regenerates `sample.tsv`.

```bash
python3 checks/positive_B/select_sample.py
python3 -B checks/positive_B/validate.py
```
