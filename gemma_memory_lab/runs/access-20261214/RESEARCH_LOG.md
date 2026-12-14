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
