# Synthetic chain audit and two counterexamples

**The arithmetic checks passed. The path task admits a perfect shortcut.** A retriever that ignores every directed binding recovered 512 of 512 required routes per regime. A second, question-independent writer improved exact path accuracy in the base regime from 44.34% to 85.55% without waiting for any corrections. Both are post hoc controls. They change the interpretation of path gains, while the comparison of competing decisions for an individual report remains informative.

Scope is the original disjoint three-edge chains, independent of any subsequent testbed. An AI reviewer wrote the [audit](../tests/audit_synth.py) separately from the production implementation. No model was called. From the Study 8 directory run

```bash
./run tests/audit_synth.py
./run tests/audit_synth.py --shortcut
```

The first command includes both verification and the controls. The second runs just the controls. Verification took 48.287 seconds after initialization and before the separate shortcut calculations. It used the saved numerical outputs and exact token accounting. The quick controls ran separately in about one second on this host.

## Independent checks

| Check | Observations | Finding |
|---|---:|---|
| Development records | 1,920 | The 80 training worlds reproduce all rows, all eight learned error and gain cells and the saved table. |
| Evaluation records | 10,752 | Checked supplied fields and badge names against rendered inputs. All initial and final correctness flags, arrival times and gains agree with the diagnostic file, including 5,668 notices. |
| Policy and history combinations | 8,064 | Seven regimes, 64 shared graph seeds, 18 policies. All non-timing values agree. |
| Logged full states | 1,260 | All five serializations match byte for byte for the first two seeds per regime and policy. |
| Reconstructed states without a full log | 39,060 | Closed-form reconstruction reproduced reported summaries. Original intermediate serialized strings are unavailable for direct comparison. |
| Path evaluations | 64,512 | All path metrics agree. The 2,016 explicit logged decisions and target sequences agree exactly. |
| Aggregate rows | 126 | All fields agree, including arithmetic aggregation of the recorded positive times. The audit did not remeasure timing. |
| Risk summaries | 70 | Sample counts, prevalence, mean forecast, Brier scores, ten-bin calibration errors and rank AUC with half ties agree. Undefined AUC cells remain empty. |

The script imports the original graph generator and uses the same tokenizer file and compression algorithm. It does not call the deployment policy, simulator, diagnostic generator, packed-state codec or retrieval code. It reconstructs each state directly from the available prefix and the policy's retention schedule. Raw records use the badge identity in their stored text for decoding late observations. A linear scan resolves each edge and abstains on a missing or ambiguous match. The audit checks the complete initial and final binding sets, support, whole-path equality, sign and month, rank-independent token costs, policy choices, rescues, damage, all serialized-state costs and summary metrics. It does not independently regenerate the simulator's random process or validate the underlying language semantics.

A “policy and history” row is one action applied to a shared graph. The 64 seeds are paired across regimes and reused across policies. The sample size for uncertainty about histories is 64, even though rerunning decisions on identical histories generates many more records.

## Counterexample 1 · Reconstruct the route without remembering direction

Each component is an undirected chain of four people before its orientation is specified. Every component has three distinct role names. Every question begins at the directed source endpoint and supplies all three ordered roles. Store the alphabetical pair of names, role, month and status, omitting direction, confidence, badge mapping and subsequent observations. For each request, look for the unique **incident** edge of the requested role and orient it away from the current person. Move to the other endpoint. The first step is unique because the anchor is an endpoint. The remaining steps are unique because neighboring roles differ. The procedure recovers every requested orientation regardless of the first report and all future corrections.

This gave 100% path accuracy in every regime with 702 uncompressed bytes and 215.15625 mean zlib bytes per history in the same JSON envelope. The fixed typed executor requires directed rows, so this is a comparison against the task's informational demands. A memory omitting edge direction has no independent evidence for that direction before the query. It would be misleading to count this as 100% factual preservation. The initial anchor and relation sequence together determine the missing information.

## Counterexample 2 · Enforce chain consistency before storing the graph

Collect the three provisional orientations in each component, start from its alphabetically smaller endpoint and count how many predicted edges point along that traversal. Use this direction if at least two agree, otherwise reverse the chain. This needs no query, no truth label, no badge, and no arrival channel. It does assume that all edges in a component form a consistently directed path. All three predictions in each component are then correct or all are wrong.

| Regime | Immediate paths | Full map paths | Initial majority paths | Undirected retrieval |
|---|---:|---:|---:|---:|
| Base | 44.34% | 64.26% | 85.55% | 100% |
| Named updates | 64.26% | 64.26% | 85.55% | 100% |
| Silence | 44.34% | 44.34% | 85.55% | 100% |
| Certain arrival | 44.34% | 87.11% | 85.55% | 100% |
| Reversed arrival rates | 44.34% | 63.87% | 85.55% | 100% |
| Less reliable updates | 44.34% | 24.41% | 85.55% | 100% |
| Perfect early signal | 100% | 92.77% | 100% | 100% |

In the base regime, majority binding and path accuracy both equal 438/512. The final graph needs 750 bytes in the ordinary format and averaged 228.40625 compressed bytes. The full mapping policy got 86.52% of individual edges and 64.26% of paths correct. Thus the policy with slightly **lower** binding accuracy concentrated its remaining errors into fewer chains. With independent early-edge correctness probability p, direct path success is p³. Chain majority succeeds with probability 3p² − 2p³. At p = (.62 + .90)/2 = .76 these predictions are 43.90% and 85.48%. The high majority accuracy follows from built-in redundancy, and does not imply the method can denoise general graphs.

## Visibility, pricing and interpretation

* **Inputs.** Each decision sees an observation containing the sorted pair, true role, true date and status, two noise-derived signals, apparent confidence, tracking channel, random badge and rendered text. The provisional orientation and disagreement are simulated from ground truth with stochastic errors. They are input channels, not estimates obtained by a real parser. The three supplied attributes make the judgment a binary binding problem. The measured benefit of keeping a key is conditional on this interface.
* **Temporal isolation.** Inspection found no access to a future packet or a reference graph in the production decision functions. Updates receive the stable ordinal of the row to revise. This free incoming address presumes perfect cross-session matching. The row position persists as array order. A real deployment requiring an external identifier dictionary or entity linker would have to account for it. The test sends at most one update per row and uses a known terminal round. It cannot establish that dropping the map after a first correction or at the horizon remains safe over a lifelong stream.
* **Storage.** Initial, final and average byte, zlib and token costs match the observable payloads. Averages cover states zero through three only. A six-character hexadecimal field holds 24 useful assignment bits for the packed arm. It costs six additional JSON bytes, with a different marginal compressed size. The learned table is a 381-byte shared JSON file. It is outside the per-user state. Indexes are rebuilt from serialized rows and no uncharged per-user side file was found. Raw frames include predictor metadata and explicit notice history. Factorization shares identical repeated copies. A compact binding discards evidence provenance. The ability to act on a correction is narrower than retaining all original information.
* **Policies.** Here all full-retention methods overwrite the current guess whenever a usable later notice arrives. Therefore map, packed, raw, both, factor and defer can have identical directed accuracy by construction. They differ in storage, source reversibility and work. Deferral in this test means delaying irreversible disposal of supporting information. It does not test the value of delaying the first answer, avoiding initial inference cost, or combining conflicting witnesses probabilistically.
* **Retrieval.** All 64,512 target paths cost exactly 52 tokens in the specified output serialization. The 48-token measure is zero and the 96-token measure coincides with exact execution. For this family, correct directed evidence is never blocked by another match at the same source and role. Support and path success agree throughout. Neither of these results establishes ranking quality under limited context.
* **Calibration.** Predicted gain is the conditional mean of a signed change that can be −1, 0 or 1. Rescue is a binary event. A gain forecast can rank positive rescues, but the Brier score against rescue labels is a proxy diagnostic. For direct validation of expected benefit compare conditional mean gain to predicted gain within the same cells. The distinction is especially important when correcting an already correct edge is harmful.
* **Transfer.** Random badge identity is intentionally irrecoverable from a plain directed row. The exact one-bit sufficiency depends on two marked people, a single unknown permutation and perfectly addressed updates. Tests on a natural sentence with experimentally introduced badges still impose that last channel. Additional open-ended, unmarked or ambiguous real-world evidence alignment remains necessary to claim transfer.
