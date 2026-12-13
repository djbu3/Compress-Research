# When is it worth preserving a source?

**Study 8 literature review · 13 December 2026 · private**

The closest prior work already covers uncertainty in agent memory, deferring claims, preserving source evidence, learning from counterfactual updates, and deciding when a recheck is worth its cost. A general claim to have invented any of these would fail a novelty review. The narrower opportunity is to measure **when an observation retained today becomes useful for resolving a future ambiguity**, at the same current probability of error and after charging for the entire retained state.

This is a targeted search of 18 primary records, including 12 on memory. I checked the linked records and abstracts, with additional full-text checks on MemTact, BeliefMem, DISCERN and DAM. Recent arXiv results below are authors' reports. Their evaluations use different populations, losses and budgets. They cannot supply a numerical baseline for this study without reproducing their methods.

## The five closest precedents

| Paper | Existing result or design | Consequence for Study 8 |
|---|---|---|
| 1. Xiao et al., 2026, [Reliable Agent Memory through Fine-Grained Transactions](https://arxiv.org/abs/2608.03699v6) | MemTransit distinguishes accepted, pending and historical information. MemTact learns by comparing outcomes of alternative transactions, including revision, rejection and deferral. It evaluates both individual and sequential updates. The substantially revised v6 is the relevant version. | Closest algorithmic precedent. A pending fact is already a distinct action. The useful contrast asks how much value remains in the exact source after the proposed claim is available, and for how many steps. Predict the gain from retaining it rather than matching an annotated action alone. |
| 2. Liao et al., 2026, [Belief Memory](https://arxiv.org/abs/2605.05583) | BeliefMem stores rival interpretations with probabilities, updates them using Noisy-OR and exposes alternatives at retrieval. Its appendix includes storage, update and retrieval costs. It reports benefits on LoCoMo and ALFWorld. | Keeping a compact set of hypotheses is a strong alternative to a raw copy. Compare its size and recoverability when the true interpretation is absent from the initial candidate set. Duplicated paraphrases can make unwarranted independence assumptions consequential. |
| 3. Ahuja et al., 2026, [DISCERN](https://arxiv.org/abs/2611.15729) | An additive graph preserves distinct entities, provenance and historical values. The reader resolves identity, time and abstention at query time. Evaluation includes a synthetic enterprise benchmark and LoCoMo. | Late binding has a strong precedent. A full-source or reversible control should get the same chance to resolve at read time. Distinguish use of the source during an update from its use during a query. |
| 4. Sun et al., 2025, [Beyond Heuristics](https://arxiv.org/abs/2512.21567) | DAM formulates memory maintenance as sequential decisions, with value and uncertainty estimates for candidate actions. The authors position this as a conceptual framework. | The broad mathematical framing is established. Test whether the actual marginal return on preserving evidence can be predicted when different future streams share a prefix. |
| 5. Wu, Ding and Huang, 2026, [ERRAND](https://arxiv.org/abs/2609.29545) | A recheck consumes the same action budget as useful work. An index compares the value of resolving a doubt with the opportunity cost of active verification. The authors test it in two changing tool environments. | This is especially close to pricing information in persistent memory. Passive receipt of additional conversation differs from making an active check. Waiting can impose storage and interim retrieval costs even if the new observation is free. |

## Reliability, conflict and compression

| Paper | Evidence and relevant control |
|---|---|
| 6. Yang et al., 2026, [When Personal Memory Has No Single Answer](https://arxiv.org/abs/2608.13921) | TANGLE uses 541 cases involving unresolved contextual, behavioral or source conflicts. It compares curated and extracted memories and evaluates calibration and clarification. Separate information that might arrive later from a permanently unidentifiable mapping. An unsupported guess should remain unsupported even if it happens to match the generator. |
| 7. Owolabi, Gupta and Wang, 2026, [When to Remember, When to Abstain](https://arxiv.org/abs/2610.07100) | Category-conditioned admission thresholds reduced unsupported retention relative to a global threshold on synthetic personas. Include a simple ambiguity-type control where observable. A learned gate can otherwise win by reproducing categories alone. |
| 8. Islam et al., 2026, [LEDGER](https://arxiv.org/abs/2611.20927) | The authors combine proposals from an LLM with explicit validity intervals and source rules, adding raw-turn search for gaps. They report overlapping uncertainty among strong methods on a LongMemEval subset. Account for the archive alongside derived records and test the case where both disagree. |
| 9. Yin, Tang and Wu, 2026, [DeferMem](https://arxiv.org/abs/2605.22411) | Linked raw segments are retrieved first. A learned distiller then chooses and rewrites evidence in light of the query. Deferral here changes what the model knows at compression time and transfers work to reads. Compare cumulative update and serving costs under different request rates. |
| 10. Deng and Sinchaisri, 2026, [Stale, Misattributed, or Late](https://arxiv.org/abs/2610.10265) | The authors measure version validity, participant errors and service delays before generation. In their experiments, more recovered revision keys could coincide with worse clean retrieval. Inspect both incorrect merges and failure to merge, including cases where a correct tuple coexists with a conflicting tuple. |
| 11. Liu and Zhao, 2026, [Memory Is a Derivation](https://arxiv.org/abs/2609.36130) | DerivAudit distinguishes incomplete citations from invalid composition. A larger historical evidence window recovered support in many cases but did not consistently improve admission reliability. The grader may inspect a lawful history prefix, while a deployed reviser must work from the paid-for retained state. |
| 12. Vinayaka, 2026, [When Should LLM Agents Forget?](https://arxiv.org/abs/2611.17338) | Targeted interventions found asymmetric damage from erasing a useful fact versus retaining a stale one. Gains from deletion reversed when resolver quality fell. A simple calibration-based gate was competitive with oracle selection in the tested setting. Compare irreversible actions against retaining a recoverable version under measured error asymmetry. |

## Four mathematical precedents

| Paper | What carries over and where the analogy ends |
|---|---|
| 13. Lehrer and Wang, 2022, [The Value of Information in Stopping Problems](https://arxiv.org/abs/2205.06583) | Distinguishes irreversible stopping, buying observations and waiting passively in an uncertain environment. A memory policy can also keep a provisional decision and its source, giving up only the storage saving. The option set therefore matters to a threshold result. |
| 14. Ringel et al., ICML 2024, [Early Time Classification with Accumulated Accuracy Gap Control](https://proceedings.mlr.press/v235/ringel24a.html) | Calibrates early stopping against full-stream prediction, including a guarantee conditional on accumulated stopping times. A comparison against always retaining the history is analogous. Overlapping prefixes from one conversational history do not constitute independently drawn calibration cases. No such statistical guarantee transfers automatically. |
| 15. Mozannar and Sontag, ICML 2020, [Consistent Estimators for Learning to Defer to an Expert](https://proceedings.mlr.press/v119/mozannar20b.html) | Reduces joint prediction and deferral to cost-sensitive learning. A weak present prediction does not by itself justify referral. Here the downstream alternative depends on a future observation, a capable reader and which state survived the write. |
| 16. Verma and Nalisnick, ICML 2022, [Calibrated Learning to Defer with One-vs-All Classifiers](https://proceedings.mlr.press/v162/verma22c.html) | A consistent deferral surrogate can still give invalid estimates of expert correctness. Score current extraction confidence, future repair success and the value of waiting separately. Accuracy of the resulting decisions cannot establish probability calibration. |

## Language evaluation

| Paper | Application and limit |
|---|---|
| 17. Han et al., EMNLP 2018, [FewRel](https://aclanthology.org/D18-1514/) | Wikipedia relation annotations were obtained through distant supervision and crowd filtering. Verify whether each target is recoverable from the displayed text. Marked-pair orientation is a component test, with no evidence about conversation-level correction or automatic mention discovery. |
| 18. Sainz et al., EMNLP 2021, [Label Verbalization and Entailment for Effective Zero and Few-Shot Relation Extraction](https://aclanthology.org/2021.emnlp-main.92/) | Tests relation hypotheses verbalized as text against a pretrained entailment model on TACRED. This supports a frozen language comparator. A relative preference between two proposed directions can be strong when neither hypothesis is entailed. Score unsupported examples and inspect absolute support. |

## A distinction worth testing

For a fixed future update rule and reader, compare two actions on the same prefixes and subsequent observations. Let L be a loss measured on complete supporting evidence and let K be the incremental cost of keeping the source through the next decision. The one-step net benefit is

    E[L(commit now) − L(keep until next update) | visible prefix] − K.

Use a common unit of loss and cost when forming this difference. Otherwise report the paired quality gain and the cost separately. Keeping the source may restore a bad extraction, harm an already correct one, or do nothing. Even a perfectly calibrated probability of present error conflates those cases.

For a numerical thought experiment, suppose the present error probability is 0.3 in two populations. Preserving a source makes exactly half the errors repairable in the first population, and none in the second. Assume no new errors, one revision and unit loss. At a cost of 0.05 the net returns are +0.10 and −0.05. A confidence-only decision must treat these cases alike. A policy can exploit this difference **only if a legitimate pre-decision signal distinguishes the populations**. When an identical visible prefix branches randomly, a hindsight oracle may choose differently for each continuation. A deployed system must price their mixture. These numbers illustrate the distinction and are not empirical findings.

### What would change the novelty judgment?

1. Hold the extraction and retrieval models fixed. Randomize whether, when and how clarifying evidence arrives. Include both a self-contained correction and a hint that requires old source wording. Only the second creates an intrinsic need for retained detail.
2. Compare the same stored representations under a fixed delay, a category rule, a calibrated confidence threshold and a predicted incremental benefit. Add a compact posterior or set of alternatives when feasible. Equalize access to metadata and future processing opportunities.
3. Show gains at matched cumulative bytes over time, query budget and update cost. Separate eventual recoverability from premature wrong commitments during the wait. Hidden duplicate histories or free cached rescoring change the decision problem.
4. Require an independent longitudinal language test with genuine clarifications and unresolved cases. A strong single-edge natural-language score and an exact synthetic optimum establish separate capabilities. Together they do not establish that the policy transfers.

**Assessment.** A controlled distinction between present uncertainty and the recoverable value of a retained source could be an informative result. The decision-theoretic identity itself is elementary. Without comparative evidence under distribution shift, claims of a new memory algorithm, a universal threshold or publication readiness are premature. The search is not exhaustive. In particular the primary text of a potentially relevant anonymous OpenReview submission on uncertainty-gated relational memory was inaccessible behind browser verification, so it is excluded from the 18 verified records.
