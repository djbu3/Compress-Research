# Invention record

These are research hypotheses, including negative results and unrun designs. The table consolidates the search after the experiments. Only the cutoffs in [the protocol](PROTOCOL.md) and [comparison choices](LOCK.md) were fixed in advance. A high score here never licenses a claim of novelty.

## Fifteen primary candidates

Each first column describes the procedure. The second gives its proposed distinction, mechanism and predicted direction. The third gives the cheapest falsifier and the value of a negative result. The [literature map](LITERATURE.md) links the named references. “Negative value” asks whether a failure advances the research question.

| # and proposed algorithm | Distinction and expected effect | Smallest discriminating test and negative value | Closest work |
|---|---|---|---|
| 1. Promote a neighboring turn by the joint relevance logit with a penalty when the pair weakens its anchor. | Use a local counterfactual with one frozen relevance model. Expect more complete local facts per delivered token. | Compare against direct pair ranking and maximum pair score on two dev histories. High negative value if the extra anchor pass is wasted. | SCAR, LMVU |
| 2. Build a temporary BM25 index on overlapping date-local pairs and rescore only 32 pairs. | A compact deployment with zero persistent learned keys might match the more expensive dense shortlist when entities are mentioned verbatim. | Compare against dense pairs at 32 and 96 on dev and count bytes. High negative value as a test of sparse proposals. | Raw-RAG, MemFit, ContextFact |
| 3. Generate short third-person event reports independently and attach the report date afterward. | Retain relational bundles with one read of each session. Expect less writer work and fewer date substitutions at similar storage. | Blindly compare grouping against separate statements under matched source and limits. Inspect date errors. High negative value for temporal design. | ContextFact, Multi-Granular Tree Memory |
| 4. Admit event records by personal detail per charged token. | Recompute the selection over the active buffer and arrivals, never retired facts. Expect more acquisition than old-first and more survival than FIFO. | At 1,000 compare FIFO, keep-old, hash and detail-only. High negative value exposes whether the buffer alone sets the ceiling. | MemStrata, PACMS |
| 5. Decline optimization when accepted alternatives are locally dominated. | Test the decision to spend effort before solving. Predict tiny gains on fixed weak pools. | Compare the archived greedy and integer solutions and count undominated choices. High negative value since it identifies cases needing guarantees. | Learning to Branch, MemCompile |
| 6. Store alternating speakers implicitly and encode only exceptions. | Lossless local grammar, preserving content and enabling rebuild of every key. Expect fewer text tokens with identical evidence. | Round-trip every prefix and compare against DEFLATE. Medium negative value if implementation costs exceed savings. | Raw-RAG, MemFit |
| 7. Reserve space for rare words by marginal vocabulary coverage. | Discount retellings of already represented topics. Expect benefits at medium budgets. | Compare with a static detail priority at 1,000 and 3,000. High negative value if rare details displace relationship context. | PACMS |
| 8. Use a single embedding per pair with an optional overlapping singleton index. | Compare the gain from integrating a second granularity against its complete key cost. | Match E5 pair and joint scores on dev. High negative value for deployment. | MemGAS, contextual keys |
| 9. Propagate only forward from an anchor into a response. | Direction may matter more than general adjacency. Predict benefits for short replies, losses for retrospective references. | Reverse direction on identical BM25 scores, then compare transfer. High negative value on a second dialogue format. | Structured Dialogue Refinement |
| 10. Quantize keys according to their influence on complete-evidence retrieval. | Adapt precision to discrete failures in assembled evidence rather than cosine error alone. | First test fixed sign, int4 and int8 against FP16. Defer adaptive training unless sensitivity is material. Medium negative value. | HAKARI-Bench, Han |
| 11. Treat missing temporal, role and modality slots as triggers for costly checking. | Focus a fixed verifier allowance on changes likely to alter meaning. Expect fewer undetected distortions. | Compare flagged cases against blinded incompatible spans and unflagged pairs with equal prevalence. High negative value if structure misses reversals. | MiniCheck, MemGov |
| 12. Limit first-pass exchange duplication across dates. | Sacrifice local density to reach more distinct sessions. Expect improvement on dispersed evidence. | Hold pair order fixed, take only the first per date before a second pass. High negative value if topical diversity distracts. | D-ACR, SpectRAG |
| 13. Emit a pair only if it fits in half of the available context, else emit the stronger lexical endpoint. | Use pre-deduplication cost as a proxy for lost opportunities. Expect partial protection from long turns. | Apply the same rule at four budgets in both corpora, after freezing all relevance scores. High negative value if a simple length gate fails. | SCAR, MemStrata |
| 14. Admit new statements based on predicted information loss from merging the previous record. | Learn a cheap loss estimate with a held-out witness removed. Predict which records merit rewriting. | First measure actual gains from bounded re-generation on the nine existing matched traces. High negative value if no teaching signal exists. | LMVU, learning to branch |
| 15. Keep distinct positive and incompatible witness groups for every necessary fact. | Separate failure before ranking from exclusion by ranking and from distortion. Expect different diagnoses compared with a single semantic model. | Regrade masked retrieved sets without access to the full record and compare binary judgments. High negative value reveals overconfidence from subset reuse. | FEVER, Bala, MiniCheck |

## Ranking for further work

Subjective 1–5 judgments after the novelty search. N, I, T, S and E denote novelty, practical significance, testability, simplicity and compute efficiency. These scores rank the proposed questions, without overriding measured outcomes.

| # | N | I | T | S | E | Decision |
|---|---|---|---|---|---|---|
| 1 | 2 | 4 | 5 | 3 | 2 | Reject as default. Dev lift over pair96 was only 1.22 points. |
| 2 | 1 | 5 | 5 | 5 | 4 | Retain as the practical short-dialogue baseline. |
| 3 | 2 | 5 | 5 | 4 | 4 | Retain where storage limits require lossy writing. |
| 4 | 1 | 5 | 5 | 4 | 5 | Cost control. No decisive superiority over detail-only. |
| 5 | 2 | 4 | 5 | 5 | 5 | Keep the pool audit. No evidence to train a solver. |
| 6 | 1 | 3 | 5 | 5 | 5 | Retain reversible codec. |
| 7 | 1 | 3 | 5 | 3 | 4 | Keep for medium budgets, without claiming general superiority. |
| 8 | 1 | 3 | 5 | 3 | 3 | Keep single-granularity deployment by default. |
| 9 | 1 | 3 | 5 | 5 | 5 | Reject universal direction. |
| 10 | 2 | 3 | 4 | 3 | 4 | Keep constant-bit controls. No adaptive codec trained. |
| 11 | 2 | 5 | 3 | 3 | 4 | Unrun as an admission rule. Do not use structure as truth. |
| 12 | 1 | 4 | 5 | 5 | 5 | Diagnostic only. |
| 13 | 2 | 4 | 5 | 5 | 5 | Post-hoc cross-corpus probe only. |
| 14 | 3 | 4 | 2 | 2 | 2 | Defer until competitive alternatives exist. |
| 15 | 2 | 5 | 4 | 3 | 2 | Retain as an evaluation instrument. Human calibration still needed. |

The [five deeper novelty checks](LITERATURE.md) concern 1–5. The nearly flat novelty scores reflect extensive overlap with prior work.

## Further mechanisms and their cheapest faithful tests

Sixteen additional experiments bring the search to 31 candidates. Remaining proposals are suggestions, not evidence. No training sample may include a benchmark question or the benchmark's evidence.

| # and design | Cheapest test against the best relevant control | Status |
|---|---|---|
| 16. Keep atomic statements with direct subject resolution, no cross-session rewrite. | Match the event writer's session access and 640-token ceiling, score both blind. | Ran. Higher full preservation and larger states, with length failures. |
| 17. Preselect continuous regions by maximum subarray score rather than fixed windows. | Use released KadaneDial over nonoverlapping paired records, check at k and B. | Ran. Chronological prefix can discard the strongest region. |
| 18. Select a whole session using max-turn dense similarity and session-level BM25. | Compare chronological vs within-session relevance ordering. | Ran. Sessions alone too coarse. |
| 19. Use hash priorities independent of content length to resist recency bias. | Compare an online hash buffer to FIFO with exact header cost. | Ran. Control only. |
| 20. Prefer spans with explicit time anchors and preserve the anchor verbatim. | Compare static feature priority and density with the same writer. | Ran bundled in detail scoring. Temporal-only effect unisolated. |
| 21. Project neighbor thresholds through embedding similarity. | Compare one-hop SCAR with always-expanding neighbors from five anchors. | Ran as adaptation. No threshold fitting. |
| 22. Retrieve larger chunks and restore complete turns on either boundary. | Compare 256-token blocks with overlap 32 and matched returned budgets. | Ran. Long-budget recovery can improve despite poor short prefixes. |
| 23. Factor recurring participants into an alias table with scoped relationship bindings. | Round-trip every name, then blindly audit 40 interleaved kinship facts against plain events. | Speaker codec only. Relation table unrun. |
| 24. Keep an append-only ledger of state changes plus expiring current views. | On two histories with reversals, compare latest plus previous states with static event lines, charge all change points. | Unrun. |
| 25. Allocate one byte-priced exemplifying quote to events with unresolved pronouns. | Detect unresolved it/they and compare retaining one source clause against shorter event lines at 1,500. | Unrun. Needs fresh witness labels. |
| 26. Reserve an age-stratified quota of personal facts per speaker. | Two histories, 1,000 tokens, compare worst-speaker acquisition against density and FIFO. | Unrun. |
| 27. Use a learned predictive representation to flag unexpected updates. | Fit a tiny next-session embedding predictor on external text and compare novelty scores with token rarity at identical retained size. | Unrun. Risk of missing predictable but useful facts. |
| 28. Distill exact set-cover gains into a direct writer's candidate ordering. | Require nonzero improvement over greedy on 100 fixed realistic pools before any learning. | Prerequisite failed on old matrices. |
| 29. Ask for exactly one targeted alternative when a fact has no feasible support. | Reuse the nine matched bounded-generation steps and compare accepted changes per 1,000 extra tokens. | Cached test only, coverage trades observed. |
| 30. Choose a representation per update by a compactness predictor. | Select between equally priced statement and event batches on development only, then compare the selector with each fixed writer. | Unrun. Cannot access both outputs for free. |
| 31. Diversify evidence by relation argument slot rather than entity. | On two histories, rank dissimilar subject–relation–object slots from stored text at fixed token cost against date diversity. | Unrun. Needs charged extraction and ambiguous-slot adjudication. |
