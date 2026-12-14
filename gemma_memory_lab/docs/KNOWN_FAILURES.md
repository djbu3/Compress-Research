# Concrete hypotheses from the supplied handoff

These are code-visible risks and user-reported observations, not fresh measurements.
Trace each defect into the actual campaign bank before attributing a result to it.

1. **False supersession.** Historical derive_profile_items groups broad speaker/type
   slots and emits previously->now for adjacent distinct text. Two possessions may
   coexist. The shipped removal arm removes synthetic update cards; it does not prove
   each removed card was invalid. Compare original, removed and source-validated cards.
2. **Temporal precision and anchors.** The pasted engine makes last month/year into
   exact dates, can match week inside weekend, and can anchor brief phrases to an event
   date. The new annotator preserves originals and partial precision, and leaves fuzzy
   expressions unresolved. It does not reinterpret combined update cards.
3. **False provenance.** The pasted item builder assigns the first turn when citations
   fail. The new writer rejects such extraction results, retains the sources and records
   an extraction failure. A valid source ID still requires semantic support checking.
4. **Lost relationships.** Counts, sums and state queries require event/object identity,
   scope, time and modality. Set membership and correctness need explicit evaluation.
5. **Brief loss/editorial additions.** The report says evidence can disappear or an
   unsupported interpretation can enter a brief. Verify with source-backed entailment,
   including qualifiers and negations; do not rely on gold-token matches.
6. **Cache mismatch.** The old embedding cache is keyed by bank name only. This kit
   binds ordered content, encoder identity and vectors to prevent stale/misaligned use.
7. **Missing captions.** Check permitted LoCoMo caption ingestion before calling a
   question model-impossible. The new adapter preserves supplied blip_caption values.
8. **Model/protocol mismatch.** 4B, 31B, fixed-pool and joint-bank results differ.
   Same prompt hash with a different judge model is still a different evaluation.
9. **Selection overclaims.** A few failed prompted 4o-mini selectors do not show that
   selection is impossible. A selected set must retain the needed witness, corrections,
   uncertainty and contradictions. Train or strengthen only after oracle diagnostics.
10. **Routing limits.** Category-level oracle routing is not a per-question oracle
    ceiling. Learn benefit from available question/evidence, not hidden ability labels.

## Reported signals worth pursuing

The user handoff reports combined-arm repeated medians of 80.0 vs 75.3 on 85 LME
multi-session questions and 89.0 vs 85.8 on 282 LoCoMo multi-hop questions, while the
plain decomposition path loses on the full panels and BEAM sample aggregate shows no
gain. These are hypothesis-generating retrospective reports. Reconcile exact rows,
judges and paired counts before reuse; no values here are newly reproduced scores.

## Correctness direction

Test a representation × harness factorial, then targeted source substitutions. A
source-linked event/state representation is useful only if it improves final answers
without creating new unsupported relations. Preserve previous correct answers as controls.
