# Implementation provenance

Version 0.3.0 builds on `cba58ac27eeca57629dd40b4e4f1335342d53552`.
The citation normalization described in the user's local analysis was implemented here
from the supplied examples. The separate workstation commit was unavailable.
The repository handoff supplied the bundled judge text. Its SHA-256 begins with
`639f340c`. The historical internal judge fingerprint begins with `44fb3d8f`.
The LoCoMo [retrieval evaluation](LOCOMO_RESULTS.md) used the supplied dataset.
Only aggregate statistics and a reproducible evaluator are included.

Created 2026-12-15 (Korea time) as the user's requested new `mnemo_luna/` folder,
based on research repository commit `a497edfae0b046f0049e95d12322dd88f70b691a`.
All sibling code and published results are preserved in the parent history.

Design evidence:

- [Original mnemo handoff and source excerpts](../../gemma_memory_lab/reference/received_handoff.md).
- [Gemma mechanism and transfer results](../../gemma_memory_lab/runs/e4b-spark-20261214/DISCOVERY.md).
- [Matched-panel historical leaderboard](../../gemma_memory_lab/runs/e4b-spark-20261214/LEADERBOARD.md).

This code implements an inference/memory pipeline, not hidden-state steering,
weight editing, a new Gemma checkpoint or a proven accuracy improvement. The
research motivates regression cases; historical results are not scores for this
new package, model configuration or embedding service.

API behavior checked against the primary documentation on 2026-12-15:

- [OpenRouter Chat Completions overview](https://openrouter.ai/docs/api_reference/overview).
- [Provider routing and fallbacks](https://openrouter.ai/docs/guides/routing/provider-selection).
- [Errors, including errors in HTTP 200 responses](https://openrouter.ai/docs/api_reference/errors-and-debugging).
- [Embeddings API](https://openrouter.ai/docs/api_reference/embeddings).
- [Authentication](https://openrouter.ai/docs/api_reference/authentication).
- [Requested Luna model listing](https://openrouter.ai/openai/gpt-6-luna).

The requested model string is `openai/gpt-6-luna`. Published model listings are
not proof that the user's account can access a particular provider. `doctor --live`
and `demo --live` verify the current account/endpoint from the user's environment.
The defaults are explicitly labeled provider aliases, not immutable revisions.

The implementation environment had no OpenRouter credentials and no access to
the user's WSL credential file. Local fixtures and HTTP mock tests are documented
in VALIDATION.md. No live inference or new benchmark score is claimed here.
