# Experiment record

## From seven studies to a decision test

Studies 1–2 exposed the gap between storing a fact and retrieving all supporting evidence. Study 3's event writer made the first interpretation of a report consequential. In Studies 4–5 better selection and prediction of a verifier's omissions did not establish a dependable way to repair evidence. Study 6 exposed a budget shortcut. Study 7's lexical copy worked on renamed keys but failed on unfamiliar syntax, with 100/288 correct directions on its marked-kinship test. Study 8 freezes that student. The question is whether to preserve the state needed for future repair and how to use it. [Earlier guide](../README.md).

## Phase I · No fine-tuning

The first 72 source-disjoint English FewRel examples and the second 48 balance father, mother and child relations with each order of mention. All were kept separate from the earlier 288, including marked identities. The public sentences may have appeared in pretraining. The natural tests offer two marked spans. A separate AI reader graded the articles blind to keys. Another graded anonymized, shuffled event outputs without original texts. The original labels are primary. Reader disagreements n62 and c02 remain visible. There was no human adjudication. See [selection and checks](natural/DATA.md).

The [controlled generator](stimulus.py) crosses direction, January or April, claim versus possibility versus denial, and parent, mentor and partner. It changes the phrasing of the same 36 facts and separately adds an explicit legend to 24 opaque role reports. This measures alignment to phrases like “receives career guidance” and preservation of an explicitly written month. Hand and tiny are given a literal month parser. No relative time inference, actual lifetime transitions or unmarked entity discovery have been tested. A “complete” natural score concerns the one parent relationship, including assertion status. It says nothing about coverage of unrelated facts in the article.

The original event system instruction and suffix were recovered from Study 3. Each excerpt plays the role of one input, in place of a multi-turn session. The model writes prose without access to a reference or retrieval question. Structured output is requested separately with alphabetical target names. The same structured instruction is used to read the prose. This last measurement confounds writer and reader. Evaluate the human-readable prose with the separate blind audit too. The first zero-shot output often included a literal schema heading. The final parser ignores only that exact heading up to case and whitespace. Multiple rows and malformed fields fail. See [frozen controls](natural/CONTROLS.md), [initial instructions](prompt.json) and [semantic slots](revised.txt).

The second format followed the first results. It names semantic roles and changes several examples. The predeclared 48 additional cases test the entire change. The known-kin diagnostic also followed frustration with the unrestricted entailment status decision on the initial set. The scorer sees no answers at prediction time. No LLM fine-tuning or generated QA answers.

## Phase II · Isolate the value of preserving a reference

The hidden graph produces reports first. Each observation has sorted candidate names, one type, month and status, a noisy provisional direction, an agreement signal from a second simulated classifier, an apparent confidence, receipt channel, local badge assignment, report text and repeat count. Up to one later message arrives during four rounds. A tracked report has receipt probability .9 versus .15. The direction predictor has reliability .62 or .90 with displayed confidence .60 or .95. A second independent .75-accurate classifier supplies only the disagreement flag. A later message has accuracy .96 in the base case. Each edge has a 45% chance of a literal second copy. No user-level storage cap applies.

Simulator data are separate from the deployed [policy](decisions.py). Its only persistent per-history input is the previous serialized byte array. Position is the stable incident address. An incoming reference to an incident supplies that ordinal for free. The model has no hidden concurrency queue, retrieval labels, graph lookup or discarded facts. A true lifelong system would have to pay to resolve and index references that lack addresses.

| Key | Action |
|---|---|
| always | Write the compact predicted tuple immediately. Named notices can still revise it. |
| raw | Retain all observed frames including initial prediction, labels, repeats, signals and subsequent notices. Derive the current tuple on read. |
| factor | Store one identical frame plus multiplicity. This is lossless within this format. |
| both | Retain raw and materialized structured state. |
| defer | Keep the original until a notice or the horizon, then write a compact tuple. |
| map | Retain only the fact and label mapping until a notice or the horizon. |
| packed | Store the fact array plus a packed one-bit-per-slot vector encoded as hexadecimal, removed at the horizon. |
| wait1, wait2, wait3 | Keep the same map through one, two or three opportunities. |
| confidence, channel, conflict, simple | Keep a mapping for confidence below .8, tracked rows, predictor disagreement or tracked low-confidence rows respectively. |
| error | Keep when fitted error probability exceeds .22. |
| learn3, learn9, learn18 | Keep when the fitted signed change in correctness exceeds .03, .09 or .18. The .09 arm is primary. |
| gap | Keep for explicitly damaged text. |

The policy is an eight-cell conditional mean table learned on 1,920 simulated edges from seeds 8000–8079. Each cell indexes high confidence, tracked delivery and disagreement. The complete shared error and gain table is 381 JSON bytes. Forecasting and infrastructure are separate. No model receives the held-out gold or future outcomes. The same early inputs go to all policies. At a usable notice these rules replace the direction. A decision to preserve information is distinct from a decision to accept a conflicting assertion. Keeping a provisional prediction together with raw material does not delay inference. It delays irreversible deletion.

For the chain panel, use seeds 9000–9063 across seven paired interventions. The shuffle, quality, receipt and delay draws remain matched. For the repaired tree design, use 24000–24127 with base, self-contained named updates and .55-accurate late messages. Roles at successive tree levels differ. Each parent has two children, and one randomly oriented outgoing link of the requested type. Retrieve from the true request anchor and three role names only. The strict reader abstains at ambiguous matches. The structure-aware reader assumes the supplied tree constraint and breaks ties lexically. The blind reader erases all directions. Compare full evidence containment and exact ordered path. [Independent chain critique](analysis/SYNTH_AUDIT.md).

A new set of 128 trees from seeds 28000–28127 isolates early reconciliation from learned stopping. Estimate early correctness given disagreement using only synthetic development. Reverse the initial provisional prediction in cells with estimated accuracy below .5. Compare first, early reconciliation alone, always retaining the packed assignment after reconciliation, and exact and fitted waiting policies. A diagnostic oracle knows the corrupted channel. [Stopping derivation](MATH.md).

## Phase III · Test the bridge back to text

The natural-text replay retrieves by record address. Every input is a known two-name kinship dyad. The actual initial estimates come from cached model outputs on the full sentence or two words either side of the marked pair with the middle removed. Each observer randomly labels the two participants A and B. The second reader emits a delayed notice about the child by badge. It uses the full sentence when initially redacted, or the event-writer digest when initially intact. Invalid pairs suppress delivery. No reference label supplies a message. Visibility and the source of the second reading change together. This experiment measures an artificial communication protocol with natural input. A correct guess on incomplete text is an orientation hit, not proof of factual support.

Four draws per sentence per view expose both channel types twice. Knowledge of which participant was assigned A is information not inferable from the two arbitrary names. Replaying the very same notice with a name instead of a badge is the control. Rerunning all transport variants against known-kin NLI and the initial Qwen format tests how the decision depends on the reader. Post hoc invalid-only and invalid-or-gap guards are [separate](results/guard.csv). No new training. The original article is the unit for uncertainty.

The separate paired test uses all twelve eligible repeated participant pairs among the remaining disjoint public records. The two released statements are kept distinct, with names consistent across the pair. Present in both orders. Methods need only the current prediction, score or source strings to make their final choice. Reported compact serialized lengths include both names, the relation, the orientation and any gate or score. The pooled version retains both marked strings. Delivery order is a sensitivity analysis. No genuine follow-up dates are inferred.

## Limits and claim boundary

The synthetic test prices exact byte strings, including metadata and inline source copies, at the start and end of the four rounds. The terminal query builds any index from those bytes and discards it. Throughput includes this rebuild. There is no enduring per-user vector store or cost-free reference lookup beyond the explicit incoming position. Temporary work memory, frozen language models and the shared tables are reported separately. Timing data describe this hardware under load. The articles do not supply real delayed disambiguation events, and the 12 natural pairs have little headroom. Source preservation, correct interpretation, and exact path delivery must be read separately.
