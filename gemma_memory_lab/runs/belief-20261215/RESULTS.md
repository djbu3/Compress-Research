# Verification results · 15 December 2026

**No trained Gemma accuracy result yet.** The execution environment had CPU PyTorch and the LoCoMo dataset. It lacked a trained E4B checkpoint, a CUDA device, the private complete-arm journals and the original external judge template. No paid calls were issued.

| Verification | Result |
|---|---|
| New trajectory tests | 17 passed |
| Existing Mnemo v0.3.0 tests | 263 passed |
| Block 24, 30 and 36 hooks on a random 42-block Gemma 4 | Matched Transformers hidden states |
| Synthetic smoke panel | 12 groups, 48 histories, 240 prefixes, zero incomplete choices |
| CPU training | 14 methods × 3 seeds, 42 saved checkpoints |
| Fresh-process application of the GRU, seed 17 | 8 of 8 held-out forecasts and decisions reproduced |
| Second invocation with the same inputs | Reused verified captures and reproduced the same decision file |
| LoCoMo raw lexical control | 1,540 eligible questions across ten conversations, 38,554 retrieved session additions |
| Speaker-swap review | 276 candidate pairs identified, including 34 in conv-26. No labels inferred from the category. |
| Saved complete-arm journal bridge | Verified source-only and fixed-brief exports on a temporary SQLite journal with mock transports |

The CPU smoke panel used 32 training, eight development and eight test histories. A seeded random model has no trained language ability. For the scoring regression check, its full-evidence answer received 4/8 and the seed-17 GRU selected 4/8 with zero repairs and zero regressions. These values describe a software fixture. They carry no evidence about the research hypothesis.

The raw LoCoMo export yielded 480 training, 156 development and 904 test questions. With the initial question-only pass there would be 40,094 cumulative prefixes. All reference IDs aligned with the blind input records. Retrieval alone was executed for this control. There is no answer or judge score for these questions. The complete-arm export still requires real journal verification.

No recommendation to replace the previous Gemma or Mnemo reader follows. [Reproduction log](RESEARCH_LOG.md) · [Next run](NEXT.md)
