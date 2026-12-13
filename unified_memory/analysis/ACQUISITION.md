# What made it into memory?

Support is scoped to a future task. A rewritten record deserves credit only when its text preserves the required roles, values, links and status. A booking request can remain a request while the number of people who will actually come remains unsettled. The same policy applies to a declined alternative versus an accepted selection.

## Full memory and restricted delivery

|Stored view|Complete out of 76|Partial|Absent|Distorted|Complete in 192 tokens|Complete including ambiguity out of 92|
|---|---:|---:|---:|---:|---:|---:|
|Original|76|0|0|0|71 with direct reranking|92|
|Events|69|3|3|1|66|85|
|Atoms|72|2|0|2|64|88|
|Full object versions|41|18|11|6|—|54|
|Versioned atoms|43|20|11|2|—|56|

The original is the basis for constructing the evidence key, so full availability is true by construction. A source-backed packet always contains that information, even if a second view contradicts it. Direct original retrieval is measured by matching intact source turns against the approved evidence lists. This can miss an unlisted but sufficient alternative. Graph presentation uses the same versioned assertions. The delivery tests on event and atomic text are separate assessments. Atoms started three cases ahead of events, then finished two behind at the restricted budget. Nine full atomic successes failed in the short view. One full atomic loss received a short success. It may reflect either a conflict omitted by restriction or a grading disagreement. Three event successes were lost.

## Checks and ambiguity

AI agents judged 368 full views in masked order and 184 short views. Masking obscures the filename and method name, though a reader may recognize the format. A separate systematic second pass covered 96 full views. The reviewers called 78 and 74 sufficient respectively, agreed on 92 binary decisions (95.8%), and had Cohen's κ of 0.874. They can share errors and do not calibrate the reader. A single human provided [three targeted judgments](../data/human.md) about how to interpret the source. Those checks do not validate the automated evidence grades. Six of the 76 positive requests had no shared original minimal path between key author and reviewer. The primary rule allows accepted alternatives and the score tables also show the author-only result.

## Where the versioned view broke

The changes writer emitted 909 nonblank lines. Its strict wire parser rejected 82 lines across 21 prefixes. A [case review](../data/recover.csv) of the 38 failed full versions including ambiguity attributed 16 to writer omissions or binding errors, nine to parser losses, two to materializing snapshots and disputed 11 of the original judgments. These counts describe a separate, targeted, unblinded diagnosis. Even reversing every dispute would put this view at 65/92 versus 85/92 for events. No dispute or repair was used to adjust outcomes.

* n16x retained a time under the wrong restaurant for the requested interpretation. Finding the string in another record does not fix the binding.
* n20x retained an option list but dropped the line indicating a chosen ride type.
* n11x had a disputed judgment because a later search for similar films still identified the earlier requested title.

It is possible to reconstruct every accepted change perfectly and still have no usable memory of a particular event. The [structural experiment](structural/README.md) tests the former. The [support records](../results/support.csv), [panel counts](../results/preservation.csv), [rejected lines](../results/rejected.json) and [reader tables](TABLES.md) address the latter.

## Does a missing listed path mean a missing proof?

After the 27B run we investigated a separate measurement problem. Among 76 unique-target requests, compare the three source-backed views raw, raw_ce and unified. Keep proposals with correct mode and full values, and deduplicate by request and cited turns. Take all 16 distinct citations that fail to contain a listed path, a fixed random sample of 16 that contain additional turns and 16 that pass exact scoring. The [sampling code](../checks/path_audit.py) uses seed 2324. A separate blinded AI reviewer saw the dialogue, new request, prior value, replacement where applicable and proposed turns. It saw neither the method, the locked paths nor the scores. For duplicated routes we show one accepted phrasing. The reviewer judged the necessity of each turn and the sufficiency of the proposed evidence.

|Locked rule|Minimal on review|Sufficient with extras|Insufficient|
|---|---:|---:|---:|
|Exact approved path|12|3|1|
|Contains approved path and more|0|16|0|
|No approved path|8|1|7|

These are stratified, deduplicated paths from correct-content cases. They supply no global false-positive or false-negative rate. For example, one reviewer accepted a bare reply about party size in light of the following correction where the locked path included the preceding question. Another judgment required the later budget increase to establish the temporal relationship even though the original budget was explicit. The sampling rule and pragmatic interpretations were exploratory. [All 48 decisions](../results/paths_checked.csv) remain separate from the original keys.

The exact path test reflects citation economy and annotation choices as well as factual grounding. On the 27B original changes, raw has 24/24 correct old and new values, 23/24 with an approved path allowing extras, and 12/24 under strict minimal matching. Losing eleven cases by forbidding extra turns does not imply forgetting eleven facts. Conversely, a correct value can be a guess. We report both criteria along with semantic evidence availability.
