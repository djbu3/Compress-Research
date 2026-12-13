# Text support audit of excluded LoCoMo references

One reviewer rechecked all 154 locked X rows across seven comparison histories. **One exclusion merits priority review. Another 41 depend on plausible extra assumptions.** The other 112 have clearer problems with using the entire supplied answer as a text-grounded reference. This audit leaves every reference, label and score intact.

## Findings

| Review status | Other authors | Self recheck | All |
| --- | ---: | ---: | ---: |
| R · Candidate for reinstatement using additional dialogue evidence | 1 | 0 | 1 |
| B · Borderline under an alternative reading | 35 | 6 | 41 |
| P · Part of the supplied answer lacks support | 22 | 6 | 28 |
| C · Conflict involving speaker, premise, timing or answer | 35 | 8 | 43 |
| I · Essential detail missing from text in a visual or object reference | 16 | 1 | 17 |
| U · Other insufficient evidence | 19 | 5 | 24 |
| **Total** | **128** | **26** | **154** |

* **conv-44 q56** asks whether Andrew moved to a new apartment for his dogs. The supplied evidence omits the strongest exchange. On September 6 at D18:18–19 Andrew explicitly denies finding dog-friendly housing, and at D18:21 says he will keep looking. At D27:9 he says he has made things work while living in the city. The last reported housing search supports “No” if the latest explicit state persists until updated. Living in the same city leaves open an unreported move within it. The exclusion is defensible under a rule requiring explicit end-of-history confirmation.
* **conv-42 q52 and q54** depend on whether one counts separate works or occasions. D15:1 and D25:2 describe two works. At D25:4 Joanna calls it the third time. At D27:13 Nate anticipates a third published movie. **conv-43 q17** likewise turns on whether two comeback narratives describe the same game. At **conv-43 q26** one series is a favorite and one is an anticipated viewing. Both names appear if the question includes future viewing.
* **conv-47 q29** has a booked departure and later evidence of travel. The exact date depends on the itinerary holding. Several questions are still answerable if the question supplies an unverified qualifier, including **conv-48 q172** for a favorite game with mom and **conv-49 q95–97, q140 and q142** for unnamed objects or artwork. These are worthwhile sensitivity cases. See all B rows in decisions.tsv.
* **conv-44 q36** asks for some favorite foods. Three suitable examples are explicit. The supplied list also includes blueberry muffins, which lack textual support. A complete-reference rule excludes this useful partial case. At **conv-42 q58**, D10:1 identifies the trilogy and D20:15 supplies both butter alternatives even though D10:19 is invalid. Other entries remain unsupported.
* **conv-50 q88** attributes Dave's walks to Calvin. **conv-49 q54** confuses Evan's knee injuries with an ankle injury involving his son. These are poor tests of text retention even when the underlying memories are correct.

## Scope and interpretation

Statuses express a single judgment about whether the original text supports the question and **whole supplied answer** under ordinary readings. R uses a specific additional direct assertion. B needs some further interpretive choice such as resolving an unnamed item from the question, assuming a planned event happened, choosing a calendar convention, or counting distinct episodes. P identifies usable content with missing components. C denotes a mismatch in the pertinent evidence. It does not prove that an analogous event never happened. I does not establish what a photo would show. When several issues apply, the status summarizes the main reason and the row records details.

The 41 B cases include 20 of the 51 excluded category 2 rows. Treat a comparison using this panel as conditional on its scope, especially for dates, plans and incomplete lists. A useful follow-up would separately adjudicate R and B, and score recoverable subsets of P under predeclared rules. None of those scores or changes were made here. The counts describe exclusions only. They cannot establish the accuracy of the included panel or quantify a change in method rankings. Rows are counted by zero-based benchmark question ID, including repeated wording such as conv-48 q61 and q93.

## Procedure and exposure

I read the X markers and original exclusion reasons, then inspected original questions, answers, cited turns and neighboring dialogue. I used targeted searches and additional sessions to check alternatives, temporal anchors and speaker roles. This was a source recheck with the original judgments visible. The audit used only the requested reference files, original benchmark and text sources, without pictures, memory outputs, rankings, inference calls or external lookup. The source searches were targeted and could miss distant paraphrases.

I previously handled dataset preparation for these histories and earlier blinded memory review for conv-44, 47, 48, 49 and 50. I also authored the 26 excluded conv-50 references, so those are self rechecks. The other six conversations have separate original authors. No claim of independent human replication is warranted.

Work occurred on December 13, 2026 from about 03:50 to 03:58 UTC. See commands.txt for the source inspection commands and the manual review inputs in 42.txt through 50.txt. From the project root run `python3 checks/exclusions/read.py build` to validate coverage of the X rows, check each cited audit turn exists and rebuild decisions.tsv and totals.csv. The table preserves the original evidence strings separately from audit citations. Session and turn references omit the leading D in the manual files. Counts by conversation, category and original authorship overlap and should be read as separate breakdowns.
