# When many past descriptions fit

All eight representations retained the current facts of all 96 histories before the first correction. The difference appeared when the receiver had to find the target from earlier descriptions. In high churn, separate field sets correctly rejected **all 127 invalid requests** while identifying only **6 of 224** changes that needed to happen. Aggregating these very different actions can hide near-total failure to update.

## Test and replay

Each history supplies eight named plans and 56 typed observations with **explicit plan indices**. Only the next eight requests use address-free content. A request identifies all plans that ever had a single version matching two or three attributes. A unique match appends a version with the requested status. Empty and ambiguous sets both require rejection. Earlier errors can change later inputs to the matcher. The same external requests are replayed for all methods. A successful action requires the correct unique target or a justified rejection by the reference rule. An implementation can reject for the wrong reason and still score on action.

The local process usually changes one attribute. Churn also reduces vocabulary, skews plan frequency, repeats versions and changes the distribution of edit widths within a version. The difference between families combines several changes. Each family has 48 new histories. Candidate generation retries at most 80 times, so the realized classes below matter. Original probes before edits are stratified stress tests, with up to four probes per nonempty width and class per history. There were 2,425 local and 2,137 churn probes per method.

[Replay code](stream_audit.py) reconstructs the consequences of each method's own actions from the cached edit trace. It checks matching through an alternative implementation of the projection test, all 6,144 target sets, decisions and current-state error counts. Reconstructed histories are evaluator-only. Run `./run analysis/stream_audit.py` from the study directory.

## Correct decisions by true request class

Each cell counts correct decisions. Repeat means a unique target already has the requested status. Both rejection columns require refusing the edit. End counts histories where every plan has the correct current tuple after step eight. Perfect counts histories with all eight decisions correct.

| Family | Method | Change | Repeat | Reject empty | Reject ambiguous | End | Perfect |
|---|---|---:|---:|---:|---:|---:|---:|
| Local | Latest | 60/244 | 14/44 | 94/94 | 1/2 | 5/48 | 0/48 |
| Local | Field sets | 131/244 | 25/44 | 34/94 | 2/2 | 2/48 | 0/48 |
| Local | Pair sets | 244/244 | 44/44 | 91/94 | 2/2 | 45/48 | 45/48 |
| Local | Each exact method | 244/244 | 44/44 | 94/94 | 2/2 | 48/48 | 48/48 |
| Churn | Latest | 53/224 | 9/33 | 54/54 | 46/73 | 4/48 | 0/48 |
| Churn | Field sets | 6/224 | 2/33 | 54/54 | 73/73 | 5/48 | 0/48 |
| Churn | Pair sets | 194/224 | 33/33 | 43/54 | 73/73 | 28/48 | 25/48 |
| Churn | Each exact method | 224/224 | 33/33 | 54/54 | 73/73 | 48/48 | 48/48 |

Log, version-keyed atoms, deltas, ordered per-plan versions and distinct complete versions with current marked were each exact for these operations. Distinct versions lose chronology. Churn pair sets missed 30 singleton edits and applied 11 edits to empty references. Eight of the 11 changed current state. Across all methods there was no case of selecting one wrong singleton in place of a different true singleton. Churn field sets had incorrect current state at some point in every history. Five returned to matching final current state despite earlier errors.

Ordered versions improved average action accuracy over field sets by 50.0 percentage points in local histories (95% paired percentile interval 45.1–54.9) and 64.8 in churn (61.2–68.2). Field sets versus latest moved from +6.0 (−1.6 to +13.3) to −7.0 (−12.5 to −1.6). Intervals resample the 48 whole histories per family 10,000 times with seed 86171. They describe these generators and request mixtures. No multiple comparison adjustment.

## Why pairs still failed

In [churn seed 972201, fifth request](../results/typed/pair_failure.json), the cue is Ash, 8am, held. Sam's run had all three on Wednesday. Jo's run had Ash at 1pm held, Oak at 8am held and Ash at 8am open. Every pair occurred for Jo but the triple never did. Pair sets spuriously added Jo, so the update to tentative was rejected. The same spurious match also blocked the next cancellation. Checking a shared version would have avoided both.

The explicit pair lists were expensive. In churn, per-history mean zlib sizes were 541 bytes for pairs, 315 for distinct tuples and 337 for ordered tuples. In local histories distinct tuples took 402 bytes versus 395 for ordered tuples. This is a comparison of the serialized implementations in [the original table](../results/eval/overview.csv). The best encoding depends on the stream.

## Limits

The linked task follows plan, host, alias and food preference. All methods have the same fixed profile information, and the returned host and activity already uniquely identify the plan. Linked accuracy exactly equals singleton target-set accuracy for every method-history. This checks execution with typed personal premises and provides no independent test of learned multi-hop reasoning. The previous-version diagnostic forces abstention for methods without guaranteed chronology, even on potentially inferable cases. Final current agreement does not certify historical retention. The [replay endpoints](../results/typed/endpoints.csv) compare the *effects* of executed edits on shadow histories. They do not imply that those histories can be reconstructed from compressed state.

See [true classes](../results/typed/true_class.csv), [per-step classes](../results/typed/step_class.csv), [paired differences](../results/typed/paired.csv) and [all edits](../results/typed/edits.csv).
