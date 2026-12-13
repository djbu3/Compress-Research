# Positive reference audit for conv-47, conv-48 and conv-49

A second reviewer assessed 30 locked positive references originally authored by reviewer B, covering 34 alternative evidence paths. **29 rows had clear source support and one had an interpretive caveat. 23 rows had clear support and sufficient evidence for the supplied answer.** The remaining seven rows warrant caution about what a retained premise establishes. I found no unequivocally false personal premise.

| History | Eligible | Drawn | Clear source support | Clear answer sufficiency | Rows with caveats |
| --- | ---: | ---: | ---: | ---: | --- |
| conv-47 | 136 | 10 | 10 | 9 | 17 |
| conv-48 | 167 | 10 | 9 | 7 | 42, 90, 145 |
| conv-49 | 130 | 10 | 10 | 7 | 25, 51, 81 |
| Total | 433 | 30 | 29 | 23 | 7 |

## Cases to check

* **conv-47 q17** has the correct personal premise about identifying impostors. The clue already appears in the question and is compatible with multiple games. Full personal premise retention would still leave the title uncertain.
* **conv-48 q42** is the sole source-support caveat. Deborah says she listens to Sleep and describes its value for meditation and relaxation. The reference infers a purpose. The question takes a further step by asking about her yoga practice. At **q90**, reading Avalanche in one sitting only suggests favorite status. At **q145**, the reference retains that Susie helps, while the source also establishes that Susie is a pet providing company. The compressed premise loses the activity.
* **conv-49 q25** has a direct first path. Its other path dates an unspecified transformation, losing the diet and walking details. **q51** offers several valid examples of a challenge and response. Any single path covers part of a wider open-ended answer. **q81** requires all six facts even though a single example answers the question. Painting and driving are well supported but differ from the supplied drawing and traveling.
* Two original citation issues did not undermine their authored replacements. At **conv-47 q38**, D4:36 does not exist. D13:3 gives the dream job offer. At **conv-49 q31** three IDs are packed in one evidence string. D4:4, D4:6 and D9:1 were checked individually.

These cases show how a reference can either give credit with only part of an answer available or require more facts than a useful answer needs. The direction and magnitude of any effect on measured method differences remain unknown. The judgments are conditional on these questions and the stated rubric. A rate from this small, equally allocated sample should not be treated as a population error rate.

## Procedure

Within each history I excluded X and N rows, checked positive rows belonged to categories 1 through 4, and took the ten lexicographically smallest lowercase SHA256 hex digests of the UTF-8 string `17|positive|conv-N|qid`. The history number and zero-based question ID are decimal integers with no leading zeros. I checked the draw using a second implementation with sha256sum and C-locale sorting. The 30 questions include 4 in category 1, 5 in category 2, 5 in category 3 and 16 in category 4.

For each row I read the question and answer, source turns cited in the benchmark and the authored reference, adjacent messages, and targeted related turns. I inspected each conjunction and each alternative. Source support asks whether the dialogue grounds the personal premises in context, allowing ordinary date and pronoun resolution. The review notes identify relevant additional turns where isolated citations lose context. Answer sufficiency asks whether retaining the stated evidence gives the information needed for the benchmark answer and whether the requirement fits the question. This permits ordinary background inferences in category 3. A valid personal premise can still leave a particular answer underdetermined.

The unit of review is one benchmark question. Y means clear, B means a material interpretive or scope concern, and N means a definite failure. A caveat on one alternative is enough for a B. The sufficiency concerns include possible mismatches in benchmark wording and breadth. They should not be counted as proven factual errors.

## Scope and prior exposure

This was a separate review of another author's work by a model-based reviewer. I previously handled dataset preparation, masked memory reviews on these histories and an audit of the excluded references. I had therefore seen some related facts. I used only the locked references, original benchmark and original text for the current judgments. No model inference service, external source, experiment output, annotation key or ranking was consulted. No experiment label or reference was modified.

Work took place on December 13, 2026, from approximately 03:57 to 04:00 UTC. The manual reviews are 47.txt, 48.txt and 49.txt. decisions.tsv includes sample digests, QA and reference text, review spans and individual reasons. Commands are recorded in commands.txt. From the project root run `python3 checks/positive_C/sample.py build` then `bash checks/positive_C/verify.sh` to regenerate and verify the sample.
