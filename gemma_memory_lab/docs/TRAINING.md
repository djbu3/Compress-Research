# Improving the Gemma 4B model

This kit runs inference comparisons and supplies traces. It does not bundle an
unverified DPO trainer or claim to reproduce the unavailable teacher's original pairs.
Astra should inspect and reuse the actual local training infrastructure when a model
change is supported by the diagnostic evidence.

## First distinguish the trained function

Separate a 4B extractor, distiller, evidence selector/verifier, and reader. Compare a
base/SFT checkpoint, the reported Round 1 DPO and new candidates with the same source
material and other roles. The historical Round 1 was reportedly trained as a distiller
but also evaluated in joint extraction/distillation; applying the weights to two roles
is not the same intervention as training both roles.

## Verified targets

Start with supervised examples grounded in original conversations. Good hard pairs:
coexisting possessions vs explicit replacement; completed sale vs plan; correction
vs later recollection; event date vs report date; one repeated event vs two events;
complete set vs plausible subset; unknown vs zero; exact vs approximate dates.

Keep source group, source IDs, exact quotes, original statement, decision label and
independent validation in each training record. Include counterexamples and successful
incumbent cases, not only failures. Exclude evaluation/confirmation sources and their
variants before generating teacher data. Freeze training/validation membership.

For a selector, train complete evidence sets, including qualifiers/corrections and
necessary relations. Independent item relevance is insufficient for multi-fact tasks.
For a writer, score whether later questions and updates remain answerable, while
keeping those evaluation questions outside the constructor's inputs. For a verifier,
measure false approval and false rejection against a separate source audit.

## DPO / RL after the supervised diagnosis

Preferences must be fact-checked, not only filtered by one downstream judge label.
An attractive brief can add an unsupported interpretation while preserving enough
words for a generous judge. Evaluate supported claims, required evidence preservation,
abstention behavior and independently judged final answers. The primary objective is
answer correctness; do not add efficiency, length, token or cost penalties.

If learning retrieval actions, define state as available question+evidence and actions
as source search, targeted expansion, identity/state resolution, verification, answer,
or supported abstention. A one-shot path choice may be a contextual bandit; sequential
search changes the state and needs a sequential decision formulation. Establish simple
controls before an RL campaign. Never give the policy gold answers or oracle categories.

## Promotion

Pin base/checkpoint/adapter hashes, training data source groups, objective, prompts,
seed and software versions. Compare on frozen development and then untouched sources.
Retain incumbent weights. A checkpoint that wins a calibration panel must still replay
the actual benchmarks before replacing the incumbent in a benchmark claim.
