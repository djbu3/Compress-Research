# Where cost and correctness diverged

**Scope.** 58 short held-back human Taskmaster histories, 92 initial requests, 76 answerable including 40 changes, 16 genuine ambiguities under the key, plus 16 conditional replies. Two pretrained readers, identical frozen instructions. All outcomes are counts on this selection. See the [complete tables](analysis/TABLES.md) for every arm, panel, mean cost, observed frontier and paired difference. These data have different units from the earlier LoCoMo study.

## Main comparison with the 27B reader

|Memory and view|Bytes|Stored /76|Delivered /76|Target /76|Content /76|With complete citations /76|Strict /76|Strict with support /76|Strict updates /40|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|Full source|468|76|76|74|72|61|44|44|18|
|Full events|366|69|69|64|64|53|38|36|15|
|Full atoms|429|72|72|70|69|57|41|39|17|
|Versions alone|288|41|41|52|52|34|22|15|12|
|Temporal graph|288|43|43|55|55|37|23|15|13|
|Source + versions|681|76|76|69|68|60|46|46|18|
|Source reranked, 192|468|76|71|70|68|61|49|49|22|
|Version routing, 192|681|76|57|57|57|52|44|44|24|

Target requires the correct operation and value or item being replaced. Content also requires the replacement. Complete citations allow extra turns if one full approved path appears. Strict requires exact chronological citations and, for an edit, a successful write and replay. Support additionally requires a sufficient stored and delivered representation. The source version receives availability credit by construction. A reader can guess correctly from a partial view, as seen in the version-only rows. The [sensitivity table](results/large_sensitivity.csv) keeps these endpoints separate. All summaries here refer to requested changes, never external execution.

**What changes the decision.** Adding versions to full source raised strict recovery by 2.6 percentage points with a paired 95% interval of −8.1 to +13.7. It reduced correct content by four cases and left strict updates at 18. Direct reranking versus reading the full source gained 6.6 strict points [−1.4, +15.3] and versus full events gained 14.5 [−1.3, +29.7]. Full and restricted source tied at 61 when extra citations were allowed. There is no clear strict winner over both controls. Version routing had the highest strict change count among these rows but found 13 fewer targets than direct reranking, a −17.1 point difference [−27.8, −6.8]. These [paired intervals](results/large_paired.csv) quantify variation over histories, conditional on the selected key and one deterministic inference per input.

On 24 genuine next-turn changes the full source supplied correct content on all 24. Exact path scoring reduced that to 12. Direct reranking gave 23 and 15, and the source plus versions gave 20 and nine. For 36 transfer questions the corresponding strict counts were 26, 27 and 28. Direct reranking achieved 10/10 factual, 9/12 temporal and 8/14 relational or multi-link. Even here, 14 probes cannot establish broad multi-hop generalization.

## Why the citation metric matters

Full dialogue lost four positive cases at value or interpretation and 28 more at strict citation. A separately blinded reviewer accepted nine of 16 distinct correct-content proposals with no listed path, and questioned the minimality or adequacy of four of 16 sampled exact matches. The [audit](analysis/ACQUISITION.md) leaves the keys unchanged. Score movement under extra turns or alternative interpretations is measurable, so exact citation failure alone is weak evidence of factual loss.

## What the user would experience

Full source under the 27B reader asked on 4/16 ambiguous inputs, and changed memory on the remaining 12. Six of those guesses matched the intended values in the separately specified counterpart. Their targets were still underdetermined. It asked unnecessarily on 0/76 clear cases and made three incorrect clear edits. Source plus versions asked on 3/16 ambiguous inputs, made 13 unauthorized changes and seven incorrect clear edits. Reranked source asked on 3/16, made 13 unauthorized changes and five incorrect clear edits. An incorrect clear edit is distinct from a correct edit with excess citations. [Burden](results/large_burden.csv) and [conditional traces](results/large_repairs.csv).

Expanding from 192 tokens to all source after the three reranked ASK decisions produced three more requests for clarification. One cooperative reply in each of the three yielded two correct-content changes and no strict changes. If every ambiguous request came with a distinguishing reply, reranked source would instead recover 11/16 correct-content and 9/16 exact updates, at the price of 16 user replies. This controlled intervention tests the value of additional information. It assumes someone can elicit it. [Disclosure](results/large_disclosure.csv) and [fallback](results/large_fallback.csv).

Mean response confidence on 52 full-source commits was 0.911, while 37/52 had correct authorized content and 18/52 passed strict scoring. At a 0.95 cutoff 19 edits remained, including two unsafe ambiguous edits and 13 strict hits. That added 33 deferrals, 23 on clear cases. Response probability is a poor numerical estimate of edit reliability here. It also reflects formatting and value length. [Calibration](results/large_calibration.csv) and [thresholds](results/large_risk.csv).

## Identical evidence, different readers

The smaller reader scored 21/76 strict on full source, 20 with versions added, 24 on reranked source, 16 on events and 14 on atoms. On full source the 27B reader succeeded alone 26 times versus three for the 4B reader. The paired difference was +30.3 points [17.8, 42.5]. On reranked source it was +32.9 [21.1, 44.6]. Adding versions for the 4B reader moved strict performance by −1.3 [−13.0, +10.5] versus full source. The smaller reader never asked for clarification on the initial cases under any presentation. It committed 14/16 ambiguous full-source changes. [Paired reader contrasts](results/readers.csv). Architecture, quantization and tokenizer also differ between checkpoints.

### Routing intervention on the smaller reader

|Method at 192 tokens|Delivered /76|Strict /76|
|---|---:|---:|
|Direct source rerank|71|24|
|Source rerank + recency|69|21|
|Add votes from full versions|57|17|
|Vote only for the changed turn|69|22|
|Divide by number of links|66|19|
|At most one vote per turn|62|18|
|Rescale total vote weight|67|19|

Scoring only change turns gained 6.6 points [−1.4, +14.9] over the original version router. Compared with direct reranking it lost 2.6 [−11.4, +6.3]. It still paid for a writer and extra ranking. Rescaling recovered most of the evidence containment deficit, with less change in strict decisions. The [retrieval screen](analysis/retrieval/README.md) motivated these [exploratory calls](results/supplement_paired.csv). There is no robust benefit over simpler source retrieval.

## Read after a real incoming change

The 4B reader saw the original 24 change requests, then answered separate old and new value probes from the updated memory. Entries below require both probes to return the correct value. Append stores the new utterance unconditionally, patch retains only an accepted generated change, and both keeps the observation and any accepted change. These are full views. A failed patch leaves no record under patch-only.

|Initial view|First pass accepted /24|Append /24|Patch /24|Both /24|Both minus append, points [95%]|
|---|---:|---:|---:|---:|---:|
|Source|23|21|17|21|0 [−16.7, +16.7]|
|Events|24|20|17|18|−8.3 [−25.0, +8.3]|
|Versions|23|13|15|16|+12.5 [−4.2, +29.2]|
|Source + versions|24|16|18|18|+8.3 [−8.3, +25.0]|

The weak version-only starting point benefits numerically from additional text. No combination here exceeded simple source append. With source alone, append recovered the old value on 22 and the new one on 23, against 21 and 20 for patch-only. Keeping both produced 21 and 24. The patch-only versus append difference on both was −16.7 points [−37.5, +4.2]. These [paired intervals](results/readback_summary.csv) are too wide for a general deletion rule.

For source, the separate one-step extension used 72.7, 49.4 and 97.8 bytes on average for append, patch and both. The actual first-pass journal averaged 94.8 bytes across the 24 originals, counting zero when rejected. It stores accepted edits with the request, citation scope and supersession link. The separate extension preserves all new observations under both even when a patch fails. See the [per-probe rows](results/readback.csv). In that file accepted describes a proposal passing the gate even when the append policy declines to use it. The cited diagnostic allows supersets for old evidence and checks the appended ID for new. A citation of a patch never independently proves its truth.

## Resource tradeoffs

|Deployment|Mean bytes|Write tokens per history|Evidence tokens per request|Ranker tokens|CPU rank ms|27B input + output tokens|
|---|---:|---:|---:|---:|---:|---:|
|Source|468|0|345|0|0|744|
|Events|366|821|225|0|0|607|
|Atoms|429|801|292|0|0|674|
|Source + versions|681|760|985|0|0|1,393|
|Reranked source|468|0|187|883|346|578|
|Version routing|681|760|188|1,978|818|579|

The 27B two-dimensional frontier for bytes and strict hits contains the temporal graph, events, atoms and reranked source. The last option consumes CPU reranking time and loses some correct values. Full source avoids the writer and ranking, and has fewer wrong actions. Under the 4B reader the bytes versus strict frontier is versioned atoms and graph tied, reranked events, and reranked source. See [all frontiers](analysis/TABLES.md), [per-request timings](results/large_cases.csv), [large costs](results/large_cost.csv) and [small costs](results/small_cost.csv). Mean decoded evidence and compressed bytes have different denominators. Each of the larger reader’s 52 accepted full-source edits added 105 journal bytes on average, including unsafe edits. These tables describe initial memory, with update growth listed separately.

The three Spark workers executed 3,771 distinct generations across their stages. Total 2,641,397 input and 100,303 generated tokens. Recorded writer, larger and smaller worker elapsed times were 224.90, 1,067.16 and 258.93 seconds including startup. All 1,443 large-reader calls stopped normally. Three small primary completions reached the length ceiling, two invalid and one parseable ambiguous edit. We retained them under the frozen parser. The [physical cost table](results/compute.csv) counts exact-input reuse. Timing per method prices logical calls with a batch-time share. No deployment latency guarantee follows. Model loading reported 19.05 GiB for the larger model, 4.26 GiB for the smaller, with 6 GiB of KV cache reserved per worker. Peak host RSS for the parent processes was 1,721,488, 2,111,516 and 1,717,404 KiB. Device peak usage across all subprocesses was not measured. Review work, data selection and developer time are excluded from model costs.
