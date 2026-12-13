# Can an extractor trained on synthetic text tell who is whose child?

The external test uses 288 English Wikipedia sentences from [FewRel](https://aclanthology.org/D18-1514/). The released head and tail spans identify a target pair. We replace both spans by single @-marked names, preserve the surrounding text, and ask a frozen system to place the child and the parent at the correct endpoints of a directed edge. Only text enters the model. Each original sentence appears twice, once per name assignment. These are 288 evaluation units. The 576 renderings check name sensitivity.

This is a narrow transfer test. The pair is given and all examples concern kinship. A high score could reflect learned cues for possessives or birth descriptions. It cannot establish entity detection, relation discovery across many predicates, dialogue tracking, storage fidelity or path execution. Additional unmarked people and chronology can make binding difficult. Wikipedia language is different from casual chat. The procedure uses public examples as a held-out test for synthetic training. Official FewRel training and validation splits are pooled for the experiment because neither was used to fit or choose models. No official few-shot result is claimed.

## Construction locked before inference

See the [plan](PLAN.md), [source hashes](source.sha256), [selection code](fewrel.py), [panel digest](panel.sha256) and [execution log](log.txt). Data come from [THUNLP at revision 278a231](https://github.com/thunlp/FewRel/tree/278a2315d2138810a379cd8d5718914dc56e2582/data). The authors used distant supervision and crowd filtering. These labels can rely on information beyond the current sentence.

| Source PID | Release split | Child span | Eligible after filter and deduplication, child first / second | Selected first / second |
|---|---|---|---:|---:|
| P22 father | train_wiki | head | 337 / 323 | 48 / 48 |
| P25 mother | val_wiki | head | 309 / 350 | 48 / 48 |
| P40 child | val_wiki | tail | 309 / 332 | 48 / 48 |

The source has 700 examples per PID. Of 2,100 raw examples, 2,038 met the span constraints and 1,960 remained after removing repeated masked sentences or unordered entity pairs. Hashed stratified sampling retained 288. The longest selected rendering had 36 space-delimited tokens. We retained all selected items, with no wording filter or model-dependent replacement. [Independent source replay](integrity.py) verified masking and direction on all 576 renderings using different names.

The released PID is never an input. Even a classifier that sees only PID plus the two artificial names in occurrence order has expected accuracy 50% on our finite balanced panel, because each combination is observed equally often in each direction. Always making the first mention the child scores exactly 50%, including for requiring both name permutations correct. Pure identity choice scores 50% on individual renderings but zero on the joint criterion. This design controls those shortcuts. It does not control unknown biases in syntax, punctuation or other words correlated with the label.

## Pre-inference annotation check

One AI reviewer separate from the training implementation inspected the 30 anonymously rendered pairs chosen by a second hash order. Masked sentences were presented without split, relation, corpus key or label. Each was shown once. The reviewer recorded the predicted child and whether the relation was explicit, depended on an additional kinship assumption, or was unclear. The [judgments](judgments.csv) were [hashed](blind.sha256) before [comparing labels](blind-check.log). The training developer received no natural examples or audit labels as part of model selection.

* 23 sentences directly supported the directed edge. All 23 directions matched the annotation.
* Five required a shared-parent assumption across siblings. All five plausible directions agreed with the annotation. A sibling relationship alone does not logically guarantee that particular shared parent.
* Two were unclear. Item 14 named a parent and a grandparent of a third person while leaving the specific lineage unresolved. Item 25 relied on a grandson relationship which did not independently establish the intended parental edge.
* Including uncertainty gives 28 directional agreements, two abstentions and zero outright disagreements. Only 23/30 were unambiguously explicit to this single reader. No judgments were changed or removed. This is a small AI-assisted consistency check with no human adjudication or second independent reader.

## Scoring and interpretation

[metrics.py](metrics.py) expects one pair of predicted endpoint names per text, or None for failure, and reports fractions. It averages correctness over the two anonymizations per sentence. It also reports success under both renamings and the fraction correct under exactly one. The optional paired comparison uses the same sentence keys. Confidence intervals use 10,000 paired percentile resamples within the six PID-by-direction strata with seed 871332. These conditional intervals omit model-training uncertainty and possible clustering from recurring templates, subjects and articles. Examine differences over fit seeds independently. A fixed [lexical control](cue.py) was specified before inspecting the sampled sentences. It checks child and parent terms, possessive and preposition cues, with a first-child fallback.

[Efeoglu and Paschke](https://arxiv.org/abs/2608.03512) also study inverse direction under entity replacement. Their [derived corpus](https://huggingface.co/datasets/Sefika/FewRel_Inverse_Relations) includes inverse kinship labels. The present variant goes back to THUNLP's original spans, removes duplicate dyads, balances direction in each source PID and evaluates a synthetic-trained argument binder with two paired renamings. Directionality probes or synthetic name substitution alone should not be presented as new.

## Reproduction

Run these commands from the experiment root. FewRel is cached outside the research directory. The default is ~/.cache/learned_structures/fewrel. Set FEWREL_CACHE to another location if needed. The network fetch only accesses the three public source files, with no project information attached. The model weights and the synthetic graph generator are never needed to audit source selection.

```bash
bash transfer/fetch.sh
./run transfer/fewrel.py --verify
./run transfer/integrity.py
./run transfer/metrics.py
(cd transfer && sha256sum --check preaudit.sha256 && sha256sum --check blind.sha256)
./run transfer/audit.py check
```

Calling transfer.fewrel.load(smoke=True) returns twelve invented renderings from six hand-checked fixtures without reading the cache. The seal command was run once. Verification recomputes the panel and refuses a mismatched corpus or changed membership. From the project root, transfer.fewrel.load(names=('Mira','Liam')) returns the evaluation list. Pass only the text field to the model. All keys, answers, IDs and directions must remain in the offline grader.

A separate feasibility check counted 73 English parent-child term matches across the earlier 5,280 exposed LoCoMo turns. The 65 turns also containing at least two distinct capitalized words had no apparent pair of explicit parent and child names on inspection of those words. The [pattern count](coverage.py) is permissive and can miss names. The search did not establish absence of family relationships. Replacing narrative pronouns or kinship words with names would change the task. No new LoCoMo scores were produced in this check.
