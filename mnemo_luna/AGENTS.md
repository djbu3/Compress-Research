# Mnemo Luna implementation scope

This folder implements the user's requested memory upgrade. It is separate from
the frozen Gemma experiments in ../gemma_memory_lab. Read README.md,
docs/SCHEMA.md, docs/MIGRATION.md and ASTRA_START_HERE.md before changing it.

- Keep extractor and optional distiller on `openai/gpt-6-luna` through OpenRouter;
  keep reader `openai/gpt-4o-mini` unless the user changes the assignment.
- One extraction request per new session. Direct answering uses one generation;
  optional distillation adds one. No automatic repair, retry, decomposer, verifier,
  judge or model fallback inside those production paths. Embedding requests are
  recorded separately. Explicit manual retries are separate attempts.
- Preserve source dialogue, local identities, event/report dates, precision,
  negation, plans and explicit correction evidence. Do not infer update chains
  from same-slot adjacency, silently merge names, or assign a missing citation to
  the first dialogue turn. An exact quote is a linkage check, not a truth proof.
- Exclude evaluation labels and future reports from writer and inference inputs.
  Keep retrieval completeness unknown unless independently established.
- Keep prior research/baseline files intact. Upload code, synthetic examples and
  sanitized summaries; leave credentials, databases, private conversations and
  private traces on the user's machine.
- Do not introduce context/token/cost objectives into capability comparisons.
  The generation-call boundary is an explicit user requirement. Do not silently
  truncate sources or accept incomplete generations to meet it.
- Use meaningful offline regression tests and the synthetic live smoke. Do not
  claim answer-accuracy gains from tests, historical scores, or a different model.
- API aliases are unpinned by default. Record returned provider/model IDs and
  pin revisions where supported for any new benchmark comparison.

User approval for this implementation and Git upload is already present in the
conversation. Do not add redundant approval gates for routine fixes or verification.
