# Retain the dialogue. Be cautious about automatic edits.

**Study 10 · Research decision · 14 December 2026**

For the short service histories we tested, the simplest defensible default is a losslessly compressed transcript in chronological order. Read it directly when it fits. When the available evidence window is small, rerank adjacent source turns and keep their original order. Before changing a record, require a distinguishing cue for its target. Neither reader reliably abstained on underdetermined edits. That last safeguard is a deployment recommendation whose effectiveness was not validated here.

## What the experiment ruled out

We gave the same reader a transcript and a second view that maintained historical object versions while sharing unchanged fields. We charged both to the memory. On 58 new public human dialogue prefixes, the combined memory grew from **468 to 681 bytes on average**. It also needed one extra writer generation per history and expanded the 27B reader's mean input from 731 to 1,379 tokens. Using a better reversible binary layout reduced the combined memory to 618 bytes against 462 for matched source alone.

Of 76 answerable requests, supplying the additional versions **reduced correct content from 72 to 68**. Strict recovery of both content and the approved evidence path went from 44 to 46. The paired 95% interval for that change spans −8.1 to +13.7 percentage points. On the smaller reader strict recovery went from 21 to 20. The version representation alone often omitted the distinctions needed to identify an earlier event. Its reversible codec preserved the writer's output exactly.

![Evidence availability and use in the 27B comparison](comparison.svg)

## What survived

* **Reader error depends on what we score.** Direct retrieval within 192 tokens led on strict recovery with 49/76 for the larger reader and 24/76 for the smaller reader. Full and restricted source tied at 61/76 on the larger reader when complete paths could include additional citations. An independent review found alternative paths missing from the key. Correct values, supporting evidence and minimal citations are different endpoints.
* **Binding matters selectively.** Flattening historical fields independently admitted 4,004 false triples. Pairwise consistency admitted none on these predicted objects because almost every field value spanned one contiguous interval. A return to an earlier value can break the guarantee. This is a useful boundary condition for these data, without a general claim that pairwise graphs preserve history.
* **Action risk dominates a small precision gain.** With full source the larger reader changed memory in 12 of 16 deliberately ambiguous cases, even though the correct action was to ask. More context cannot create a missing indication of intent. Extra context and a new identifying detail have different effects.

The [results](RESULTS.md) cover all main contrasts, read-after-update checks, latency and costs. The [audit](analysis/ACQUISITION.md) separates acquisition, retrieval and evidence-key mistakes. The [review](PAPER-IDEA.md) evaluates novelty.

## Limits of this conclusion

Twenty-four revisions were actual next turns. The other probes were authored by AI agents on human histories. AI reviewers performed most evidence assessments. One person adjudicated three selected scenarios. The writer saw each prior prefix once. The experiment checks the next revision and a subsequent read, with longer chains confined to structural tests. The data cannot establish continual performance over a lifetime, calendar-time reasoning, human-level reliability or general dominance over published systems. No method cleared the condition for scaling. No training was started.
