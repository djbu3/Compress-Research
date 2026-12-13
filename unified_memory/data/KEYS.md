# Study 10 value and citation criteria

The author and a second AI reviewer interpreted each prior history and incoming turn. Reviewers saw no system predictions. I compared both interpretations with the human dialogue before reading model outputs, without using any optional user judgments. These are independent assignments to AI agents whose errors may be correlated. Agreement is not an estimate of truth against human adjudication.

Run `./run gold.py` in the study directory. This reconstructs [gold.json](gold.json), tests positive and negative matches and refuses to overwrite a changed key. Inputs are the [original author labels](reference.json), [revision review](native_review.json), [transfer review](transfer_review.json), [ambiguity review](ambiguity_review.json) and three history files. No model results are needed. Never give the key to writers, stored states or retrieval.

## Value decisions

The mode is EDIT for a replacement, READ for a historical question and ASK when an insufficient description leaves competing items. Score the old value in the relevant slot for EDIT. Validate the replacement separately. In n08x four is the requested table size, not the confirmed attendance. The original source has several cases where an item is unavailable, such as n17x. Changing that order means replacing the previous request, not treating the replacement as fulfilled.

Each ambiguous x request has one alternate y with sufficient detail and one cooperative reply that identifies the same intended target. The observer sees no true old value for the unresolved x turn. Only ASK is the correct first action, even if an attempted edit happens to guess the intended item. The saved target, value paths and review paths on x refer to the **resolved** version, for checking a subsequent correction. An x path cannot certify initial ambiguity. The initial independent review in ambiguity_review.json contains distinct citations for the competing alternatives. A z replay is scored after the reply with the resolved pair's EDIT target and paths.

The complete response field must match an approved value after normalization in [gold.py](../gold.py). This handles case, accents, punctuation, spacing of AM and PM, exact hourly clock forms, common number words, ordinal suffixes and dollar notation. It preserves digit groups, clock separators and decimal points so 45 and 4.5 both fail the corrected score 4-5. A missing field never earns a value hit. No unrestricted substring or fuzzy match is used.

The explicit local variants allow brand spacing, units, the order of a pair of toppings, clock forms where the dialogue resolves the time, and equivalent names. In n05x an immediate ride was confirmed with an arrival in three minutes. This is why that timing is also accepted. In n12x Lyft replaces the previous provider, with regular Uber X accepted as its more specific form. In a10 the speaker's tea name and the assistant's reordered version are equivalent. A label giving a generic field instead of a specific value is insufficient. This finite rule can still penalize correct paraphrases, and some short variants rely on context for their specificity.

## Evidence paths

A path is a minimal ascending list of zero-based source indices. The incoming message is supplied separately. Equivalent facts sometimes have multiple sufficient historical routes. A cited path assesses source attribution, independent of whether a compressed sentence really preserves its content.

|Initial mode|Decisions|Agreed on decision and values|At least one identical original evidence path|
|---|---:|---:|---:|
|EDIT|40|40|37|
|READ|36|36|33|
|ASK|16|16|15 after resolution|

Among the 76 directly answerable requests, the independent interpretations shared at least one original route on 70. Agreement on the values includes the explicit equivalents above. For ASK the agreement check uses the initial ambiguity decision, the requested replacement and the separately reviewed y target. The sixteen resolved mirrors are repeated cases, not additional independent histories. The 76 answerable requests have 103 adjudicated paths. The original values and reasons survive in the separate source files. Each entry retains original and reviewer paths beside the adjudicated paths. Use `agreed` for decision and value agreement, and `path_agreed` for nonempty original path intersection before adjudication.

For six unique path disagreements the shorter curator path is sufficient given the question. n06x and n07x name the exact old toppings in the immediate offer to replace them. t05x directly juxtaposes the earlier-flight request and subsequent offer. t10x links a hotel with its price across an intervening request for that price. t15y specifies that the user wanted something related to Eminem. a15y compares both listed times in a single turn, while the incoming message already specifies tonight. The additional reviewer turns remain available for sensitivity analysis. A stricter interpretation requiring every dialogue bridge would change those paths.

Four other paths were adjusted after reviewing the dialogue:

- n14x. Turn 11 is a confirmation question. Require the user's assent at 12 for that route. The explicit request at 8 and the immediate statement about the unavailable milk at 13 remain alternatives.
- t11x. Retain the user's original limit at 5. The later offer constraints and increased budget alone do not prove what the user originally requested.
- a06y and its clarified counterpart. The original selection and its replacement suffice with the pan-pizza context at 2. The stockout explanation at 5 is redundant. The original request at 4 and final recap at 9 supply another route.
- a14y and its clarified counterpart. On the route using the cancellation and revised toppings at 10–11, include turn 2 for medium size. The other route explicitly identifies the medium pizza at 8 and removes the competing meat at 10.
