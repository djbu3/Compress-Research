# What would count as a finding?

This study follows the digital experiment cycle in Vuk Rosić’s [Open Discovery](https://github.com/vukrosic/open-discovery/blob/main/docs/AUTO-LAB.md). Start with a measured failure, predict a distinct pattern under each explanation, freeze the test, execute it, retain the counterexamples and use the result to design a different test. The [experiment record](MECHANISM.md) separates the original predictions from revisions. This is a focused literature review, not an exhaustive priority search.

## Closest alternatives

| Prior work | Consequence for this study |
|---|---|
| [Press et al., compositionality gap](https://arxiv.org/abs/2210.03350) | Correct subanswers alongside an incorrect composite answer are already documented. Require a specific wrong answer that changes with the irrelevant event in a predicted way. |
| [GSM-IC](https://arxiv.org/abs/2302.00093), [GSM-Symbolic](https://arxiv.org/abs/2410.05229) and [GSM-DC](https://arxiv.org/abs/2505.18761) | Distractors, symbolic variation, controlled reasoning graphs and training against distractors all have precedents. Vary a quantity that cannot affect the correct answer. Compare using both values to replacing one with another. |
| [Four-stage decomposition of word problems](https://aclanthology.org/2026.findings-emnlp.820/) | Especially close. This work uses causal interventions to localize distractor errors in planning an operation. Our text experiments can check predictions on memory tasks and remove arithmetic, but cannot localize a circuit. |
| [Entity tracking](https://arxiv.org/abs/2305.02363), [Feng and Steinhardt on binding](https://arxiv.org/abs/2310.17191), [dynamic entity tracking](https://arxiv.org/abs/2606.08644) | Binding a value to an entity and changing that binding have been studied directly. Test owner, place, time and completion separately. A correct lookup in a different prompt does not prove that the same value was retrieved during the failed answer. |
| [Lost in the Middle](https://arxiv.org/abs/2307.03172), [Unable to Forget](https://arxiv.org/abs/2506.08184), [Controlled Memory Interference](https://arxiv.org/abs/2608.07622) | Order effects, related updates and interference among memories have precedents. Here the irrelevant event need never update the target. Reverse event order and swap the position of the same lines in the first experiment. |
| [LongMemEval](https://arxiv.org/abs/2410.10813), [PAL](https://arxiv.org/abs/2211.10435) and [Program of Thoughts](https://arxiv.org/abs/2211.12588) | Temporal answering and external execution are established directions. Give the reader the actual membership decision. Charge it for every bad or missing intermediate output and test the resulting answers on conversations too. |

## Candidate contribution and limits

The testable question is whether the **type of mismatch that should exclude an event** predicts error after the requested operation changes, across readers and representations. A stronger observation would combine exact tracking of the wrong transformation on counterfactual twins, out-of-sample risk prediction and improvement from the prescribed intervention. Each can fail separately. The prospective tests use changed tasks and one other model family. They do not establish a universal cognitive mechanism. A manuscript would need independent templates and authors, additional model families, prior-art checks on the exact estimand, and blinded review of natural error attribution before a priority claim.
