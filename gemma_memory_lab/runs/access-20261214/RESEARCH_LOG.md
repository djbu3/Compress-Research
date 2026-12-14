# Gemma memory investigation, 2026-12-14

## 1. Access and baseline, starting tree 45c4c7f

The requested APEX SSH name did not resolve even outside the network sandbox.
No matching workspace, configured host, weights, merge receipts, comparator, mnemo checkout or
canonical campaign was located in the available local files or the user's known DGX.
The latter has a GB10, but no matching Gemma 4 model configuration or export.
The handoff's model and code identifiers remain leads. They cannot identify a live run.
The lab's original 114 offline tests passed. The live doctor stopped with five missing
URL variables before making any requests. No endpoint was inferred from an alias.
No QA inference, judge calls, training, or confirmation took place.

The alternative question was whether a source-only store loses marked turns before
a reader sees them. I froze the 10 LoCoMo histories by group using seed 42, 664 dev
and 876 reserved. Prior public exposure makes both partitions retrospective.
LongMemEval-S forms one connected group (500 dev only). The local BEAM sample has
one history (20 dev only). These are distinct from the historical campaign panels.

The native LongMemEval input had 948 answer-prefixed session IDs and 13 histories
with duplicate session IDs. The adapter now uses occurrence positions and opaque
bank keys. Of 23,867 sessions, 1,475 after the question time in 76 histories were
excluded before writing, including 66 sessions with evaluator markings.
All 500 questions and the conservative pre-cutoff grouping were retained. The original
question IDs and groups stayed fixed when the bank key changed. Both native date formats
now work as report anchors. The BEAM adapter separates the probes and turn labels.
An interrupted on-disk LongMemEval conversion left incomplete derived files. These
were set aside. The audit rebuilt the banks from the intact checksummed source in memory.

Using the raw writer and the shipped BM25 direct depth 40, complete marked-turn sets
were present for 359/660 evaluable LoCoMo dev questions (664 planned), 359/436
LongMemEval (500 planned), and 11/18 BEAM (20 planned). Among sets with multiple
marked turns, 21/169, 201/258 and 6/13 were complete. The most direct next test
is to link a reply and its immediate context without assuming they describe the
same event. Compare against both unchanged seeds and the same number of ranked rows.
This is an offline structural diagnostic. Semantic sufficiency and downstream effects
remain unknown. Commands and input hashes accompany the aggregate results.

## 2. Stored dialogue links

Hypothesis: short replies lose the request that identifies their referent. Preserve
distinct source occurrences and add links to the same-turn caption and adjacent
turns in the same session. Expand once, preserving the ranked seeds. Store calendar
annotations separately. Dropping synthetic cards after expansion keeps their
linked source items available. This by itself makes no claim that an implied
update was true. No real legacy cards were present in these raw banks.

At depth 40, raw / same-size lexical control / linked complete sets were
359 / 426 / 490 of 660 eligible LoCoMo dev cases, 359 / 374 / 386 of 436 LME and
11 / 11 / 13 of 18 BEAM. The full panels were 664, 500, and 20. Linked versus
the size control recovered/lost 90/26, 19/7 and 2/0 sets. Against unchanged
seeds the counts were 131/0, 27/0 and 2/0. Keeping every seed guarantees no
structural losses in the latter comparison. The reader may still be misled.
The control included zero-score ties in input order for 12, 6, and 0 queries.

In the 170 remaining LoCoMo dev failures, 166 questions named a marked speaker,
and 68 had at least one required turn with no exact query token in common.
Next test speaker attribution at indexing and local dialogue context at ranking
while retaining the raw and linked arms. No inspected split will be called fresh.

## 3. Ranking ablations and structural freeze

Indexing each named speaker with their own text changed 359 to 379 complete sets
on LoCoMo dev at the same 40 seeds (23 recovered, 3 lost). Adding half the largest
adjacent score produced 425 (74 recovered, 8 lost). With link expansion the speaker
arm tied 490 (12/12), and the dialogue reranker reached 494 (18/14), but multi-turn
coverage fell from 53 to 52 in the latter. BEAM's expanded results tied at 13/18.
On LME the first rerank attempt aborted before producing a result. One entire
history postdates the question. The fixed reranker accepts an empty bank as no
evidence. The new run includes all questions. The label audit found 43 questions
with a post-cutoff marked turn, accounting for all 43 LME source gaps. Nine of 30
abstention variants still contain positive turn markings. These measure only
annotation presence, never answerability.

Before opening the reserved LoCoMo partition I selected the unchanged BM25 seeds
plus one hop for a structural replication. The reranker has mixed gains on
multi-turn cases. It stays a development ablation. The freeze compares only this
one method to raw and matched-size controls on the 876 reserved cases. No method
is selected for live QA. See freeze.json for the exact source file identities.

## 4. Reserved structural check

Frozen commit 262e6f2, exact code hash match. On the 876 reserved questions across
five other LoCoMo groups, 871 had resolvable nonempty marked sets. Complete sets
were 472 raw, 565 at matched size and 646 linked. Linked vs size control gained
121, lost 40 and tied 710, +9.30 percentage points (question-weighted 95% group
bootstrap 7.91 to 11.81, just five groups). Raw / control / linked on multi-item
sets were 32 / 65 / 86 of 240. There were still 122 partial sets and 103 misses.
No new tuning on these rows. Existing historical exposure rules out fresh validation.
