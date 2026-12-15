# From source recovery to intervention choice

Read the [original commitments and falsification tests](../runs/e4b-spark-20261214/MECHANISM.md) alongside the [result-by-result revisions](../runs/e4b-spark-20261214/DISCOVERY.md). The distinctions below are analytical tools. They do not establish a universal causal model of memory.

## Variables that can be separated experimentally

Follow the source turn and event time through the stored bank, retrieved IDs, optional brief, answer and judge request. A missing member at retrieval, an unresolved reference, an incorrect event inventory, an incorrect membership decision, a composition error and a grading error have different interventions. A complete occurrence label alone does not identify the failing stage. Inspect the paired prompts and hold all other stages fixed before attributing a cause.

For a sum over resolved events, let each event have contribution wᵢ, including zero for ineligible events. With a common event index, missing events zero-filled and spurious events assigned zero truth, the total error is Σ(ŵᵢ − wᵢ). Exact totals can hide opposing errors. The archived [signed-error model](../spark_e4b/residuals.py) convolves empirical conditional histograms. Multiplying per-event correctness probabilities additionally assumes conditional independence and ignores cancellation. Repeated mentions, shared ownership and correlated discovery errors challenge those assumptions. An inventory oracle is an offline intervention and cannot be used to select natural answer inputs.

## State representation and intervention

For the binary counterfactual, initial bit I and transition T imply Y = I XOR T. Changing I reverses the sign of the answer contrast when T changes. A direction measured after the interaction can encode the answer as well as I. The matched, opposite-action and rotated edits in [latent_forward.py](../spark_e4b/latent_forward.py) distinguish those effects locally. A successful decoder shows information is accessible to that readout. It does not show that generation uses the readout or that a failed linear decoder proves absence. A layer trajectory at a fixed token differs from a sequence of reasoning steps. [Divergence edits](../spark_e4b/divergence_forward.py) preserve the shared generated prefix. Report repacking and native replay mismatches.

## The selection problem

Let p₀,p₁ be predicted correctness probabilities under the two instructions and y₀,y₁ their outcomes. Write eⱼ = pⱼ − yⱼ. Expanding squares gives

    (e₀² + e₁²)/2 = ((e₀ + e₁)/2)² + ((e₁ − e₀)/2)².

Only the sign of p₁ − p₀ orders the two answers. An improvement in the shared error can leave this sign unchanged everywhere. On BEAM the reduction relative to confidence was 0.03577 overall and 0.03516 in the shared component. A separate decomposition of mean squared error into squared mean error and centered variation attributed 0.04635 to the overall mean, offset by −0.01119 in centered performance, subject to rounding. See [algebra](../spark_e4b/contrast_risk.py), [test](../spark_e4b/test_external.py) and [audit](../spark_e4b/calibration_audit.py).

This identity is exact and familiar. It predicts a possible discrepancy between metrics, not its magnitude on a new source. Difference supervision on frozen representations was tested and lost to a constant choice. A future training objective needs a prospectively validated improvement over that choice, with uncertainty on the actual fixes and regressions.
