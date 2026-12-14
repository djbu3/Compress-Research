# Packaging validation

Status: runnable implementation and offline regression checks. No live Gemma model
or benchmark accuracy is claimed by this validation.

On 2026-12-14 the complete offline suite passed **114 tests**:

```bash
python -m unittest discover -s tests -v
```

Coverage includes genuine failure conditions: evaluation-label exclusion from writer
and inference payloads; source/caption preservation; false update-card ablation; temporal
precision and ambiguity; invalid citations; unknown versus zero; event deduplication;
empty/reasoning-only/truncated model output; embedding order, identity and cache corruption;
independent judge and prompt identity; complete planned denominators; frozen split checks;
source-group leakage; changed reference answers; resume identity and newly retrieved
source expansion. Synthetic and fake-transport integration tests are not empirical QA.

The examples are synthetic wiring inputs, not a research validation set. Real experiments
require the actual checkpoint, data/banks, serving endpoints and an independent judge.
See ASTRA_START_HERE.md for that continuation.
