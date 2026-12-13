# What changed memory quality in development?

**The extra generation stage did not earn a default slot.** On nine fixed inputs, D2 saved a combined 93 stored tokens relative to JS, used 5,395 extra maintenance tokens, and left the same number of operational rows uncovered. C2 saved 91 stored tokens, used 5,980 extra maintenance tokens, and missed two more rows. With identical post-audit matrices, greedy and exact selection picked the same records in every case. The most consequential errors arose earlier, in attaching facts to turns, checking evidence, and preserving older material in direct rewrites.

This report covers the three-session pilot and controlled development prefixes. Selection and verification effects below are conditional on the generated pools. Complete-chain results and the deployment decision belong in [RESULTS.md](RESULTS.md).

## The pilot had two versions

The first attempt used unconstrained JSON. The [original traces](pilot_format_failure/pilot/conv-41/) show 130 unknown candidate judgments out of 130 attempted across 16 arm-attributed audit requests. None could be parsed under the expected contract. The unique requests account for 90 attempted judgments in 11 calls. Two constructor updates also failed joint parsing and two final direct updates failed schema validation. Fourteen of 24 updates recorded at least one error. This attempt used 51 attributed requests, 36 submitted requests, 81,709 attributed tokens, 58,058 submitted tokens and 51.57 seconds of run wall time. It measures a format failure. No arm ranking uses those outputs.

The [repeat](pilot/config/) constrained response structure, including the exact number of items and labels for each audit. The direct instructions were also strengthened to emphasize history and conservative replacement in F. These changes confound before/after quality comparisons. The [joint, second-stage and audit prompt text](pilot/config/prompt_manifest.json) stayed the same. The repeat had 24 updates, 36 constructor and 19 audit calls charged to the individual trajectories. Identical inputs could share actual requests. The service processed 43 requests and 71,519 tokens over 57.89 seconds. Charging each arm separately gives 86,408 tokens. No candidate judgment was malformed in the repeat. One included an explicit unknown. C2 B session 2 hit the 420-token generation limit in stage two and discarded that proposal. Its cost remains included.

After the repeat, the direct B prompt for nonempty histories changed again. Development required separate history and current arrays and charged their combined serialization. A shorter variant imposed line and word targets. See [prompts.py](prompts.py), [construct.py](construct.py) and the actual prompts saved per update. The pilot B1 and B2 figures measure the earlier complete-rewrite prompt. Each ended with January lines only despite substantial unused capacity.

## Sequential pilot on conv-41

Each method advanced using its own stored text. B enforces a 1,000-token complete state. F prioritizes preservation. The two sizes in the endpoint column are tokens and UTF-8 bytes, including dates and newline delimiters. Fact columns show full recoveries against the [independent source panel](ledger/conv-41-pilot.json). New acquisition and conditional historical retention concern the transition from session 2 to 3. Conditional retention only tracks facts recoverable at session 2. A high fraction can coexist with poor acquisition.

|Track and method|After S1 /27|After S2 /70|After S3 /103|New /33|Historical held|Unsupported /4|Early QA F1 ×100|Endpoint tokens / bytes|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|B B1|13|8|14|14|0/8|0|24.54|262 / 1,217|
|B B2|13|12|14|13|1/12|0|24.54|281 / 1,306|
|B JS|10|11|23|12|11/11|1|50.80|506 / 2,138|
|B C2|10|23|32|9|23/23|1|44.04|721 / 3,278|
|F B1|13|22|37|15|22/22|0|66.80|634 / 2,894|
|F B2|13|22|37|15|22/22|0|66.80|634 / 2,894|
|F JS|12|26|49|23|26/26|0|53.81|1,182 / 4,846|
|F C2|10|22|31|9|22/22|0|40.22|961 / 4,137|

The [separate blind reviewer](blind/pilot/REVIEW.md) evaluated entire states for retention and the first testable assertion of four sampled lines per endpoint for unsupported additions. There were 26 unique sampled lines with two unsupported first assertions. The narrow claim sample cannot establish accuracy of whole records. [Early QA](qa/pilot/early_s03/scores.csv) covered nine eligible questions per endpoint, one multi-hop, two temporal and six single-hop. JS F and C2 F each had one answer error retained in scoring. The 72 QA requests used 55,617 tokens and 3.29 seconds of elapsed time under concurrency. These early scores describe a single conversation. No generalization or noninferiority conclusion is justified.

|Track and method|Stored tokens S1 → S2 → S3|Generation calls / tokens|Audit calls / tokens|Update p50 / p95 seconds|
|---|---|---|---|---|
|B B1|226 → 253 → 262|3 / 4,137|0 / 0|7.64 / 7.79|
|B B2|226 → 252 → 281|6 / 9,265|0 / 0|15.42 / 15.93|
|B JS|209 → 333 → 506|3 / 5,614|5 / 8,933|11.53 / 25.00|
|B C2|177 → 461 → 721|6 / 7,369|6 / 9,556|16.60 / 26.72|
|F B1|162 → 385 → 634|3 / 4,256|0 / 0|6.16 / 8.09|
|F B2|162 → 385 → 634|6 / 9,349|0 / 0|8.95 / 9.02|
|F JS|301 → 727 → 1,182|3 / 5,894|4 / 7,263|14.18 / 16.29|
|F C2|281 → 658 → 961|6 / 7,292|4 / 7,480|15.89 / 17.43|

Tokens include inputs and outputs. Percentiles are descriptive across just three updates under concurrent load, with shared requests. [Raw timings](pilot/usage.csv) and [state traces](PILOT.md) preserve that distinction. Both F direct approaches stored identical bytes at all three sessions. The second direct request provided no measurable benefit here.

**All six B candidate-method updates missed operational targets despite fitting the cap.** JS missed 3, 16 and 3 of 15, 30 and 21 rows. C2 missed 3, 2 and 7 of 15, 22 and 34. The provisional full covers all fit, so failures were already present at audit closure. Every F candidate update also failed the audited full-cover solve. Its continuation retained the best admitted partial solution and appended the nominated source turns with no additional coverage credit. See [robustness.csv](pilot/robustness.csv). JS actually left 3, 5 and 8 unmatched in the partial matrices, C2 left 3, 4 and 3. The 71 and 69 nominal omissions in [method_summary.csv](pilot/method_summary.csv) count every row of failed all-or-nothing solves. The corresponding continuation counts are 16 and 10. Neither measure counts independent historical facts lost. In particular, JS F acquired many facts from copied turns while exceeding 1,000 tokens.

## What actually failed in verification?

A syntactically valid answer could be logically inconsistent. Across the repeat's four candidate trajectories, 138 of 165 attributed judgments compared a generated atom to itself. The auditor denied literal retention in **52/138**. Candidate support and target support disagreed for **16/138** identical strings with the same evidence. These counts overlap. Counting only submitted requests gives 47/112 and 16/112, respectively. In JS B session 2 alone, 15 of 20 identities were marked unretained and 16 received inconsistent support. Identity entails retention of the proposed wording even when local source support fails. It does not authorize admission without checking grounding.

For an independent comparison, the [blinded candidate review](expert/README.md) includes the 55 new JS B pilot candidates, and covers 46 actually sent to V3. Two audited cases contained an uncertain reference label. Of the remaining 44, **33 had at least one different judgment**. Grounding differed for 14/44 candidates, target-source support for 30/49 edges and retention for 22/49 edges. Admitting a candidate in full means granting every claimed edge. An accepted edge requires all three checks to pass.

|Session|Definite audited candidates|Invalid accepted in full|Valid rejected in full|Incorrect admitted edges / all admitted|Selected with insufficient local support|
|---|---:|---:|---:|---:|---:|
|1|16|3/6|0/10|3/15|0/10|
|2|20|5/19|1/1|6/6|3/3|
|3|8|3/6|1/2|4/5|3/4|
|Total|44|11/31|2/13|13/26|6/17|

This counts errors relative to local evidence and a second model's judgment. The full-session text exposes why some discrepancies arise. Session 2 n11's playground question appears at D2:15 outside its nominated window. Session 3 n3, n4 and n7 have relevant supporting dialogue at D3:5, D3:7 and D3:14. By contrast, session 2 c1 asserts a wrong calendar date even with the whole dialogue available. In session 1, c4 is grounded as prose but was credited with n12, a feeling absent from its text. These distinctions matter when interpreting selected unsupported rates.

## Nine matched prefix inputs

The first three JS B inputs for each of conv-26, conv-30 and conv-41 form the comparison. Each replay starts from the exact JS predecessor bytes. The check script verifies fact lists and initial candidate hashes. There are 243 operational row appearances, including repeated historical records. All averages and sums here describe these short replays. No separate endpoint QA or independent long-term retention claim is made for these counterfactual choices.

**Greedy versus MIP.** Applying JG to the same closed JS matrices returned the identical selected ID set in 9/9 cases. When JG obtained its own audit calls on the same initial pools, the audit prompts were identical in all nine comparisons, but the returned labels agreed exactly in only four. The independent JG and JS totals both missed 43 rows. The four-token difference in summed sizes cannot isolate a solver gain. Summed solver time including each method's actual provisional, pricing and final solves was 232 ms for JG and 547 ms for JS, under concurrent load.

**Proposal choice.** Each targeted policy ran a separate live batch per input. All used a new atom as anchor, IDF-weighted lexical cosine, up to five neighbors considered, at most three partners with cosine above 0.085, and at most two nonoverlapping groups. S2 ranked similarity sums, D2 ranked the anchor price, and C2 ranked the group's price sum. Numeric prices were hidden from generation. Any pair of policies had the same ordered groups on just one of nine inputs. These are genuine generated alternatives. They estimate ranking-policy effects, with model and audit variability. They do not test showing prices in a prompt.

|Policy|Missed rows in conv-26 / 30 / 41|Total missed /243|Sum stored tokens|Selected stage 2 / proposed|Stage 2 in / out|Audited candidates|Audit tokens|All maintenance tokens|
|---|---|---:|---:|---|---|---:|---:|---:|
|JS|14 / 7 / 22|43|4,213|—|—|146|26,712|43,559|
|JG|14 / 7 / 22|43|4,209|—|—|146|26,711|43,558|
|S2|16 / 11 / 17|44|4,301|5/18|3,739 / 1,023|142|27,661|49,270|
|D2|14 / 10 / 19|43|4,120|8/18|3,569 / 772|142|27,766|48,954|
|C2|16 / 9 / 20|45|4,122|5/18|3,875 / 998|138|27,819|49,539|

Every row is charged the same 12,947 input and 3,900 output tokens for joint construction, even though replays reused that pool. Every method used 16 audit calls. The live replay jobs ran for 9.50 seconds on conv-41 and 14.69 seconds on the other two conversations under concurrent execution. The original JS requests ran earlier. Audit budgets were hit for conv-30 session 1. Two malformed merge proposals in conv-26 session 1 were excluded for all policies.

C2 beat JS on omissions in two updates, tied in two and lost in five. Compared with S2, C2 used less summed storage in all three conversations but missed three more rows in conv-41, two fewer in conv-30 and the same number in conv-26. D2's apparent efficiency was concentrated in conv-26. Its omissions relative to JS changed by 0, +3 and −3 across conversations. A storage saving may result from losing more information. The small sample and unstable verifier offer insufficient evidence for default dual guidance or a conditional trigger. [Paired rows](paired/paired.csv) preserve the individual cases.

## Verification on frozen natural pools

An independent Codex reviewer examined all 173 new JS B proposals with 218 claimed edges before seeing the key. Excluding 11 candidates containing an uncertain judgment leaves 162 candidates and 200 edges. Of these, 109 candidates failed at least one check, 53 passed all, 139 edges were negative and 61 were positive. The denominators below are pooled. Bracketed intervals for the bad acceptance rate use all 27 ordered three-conversation bootstrap resamples. They are descriptive and highly sensitive to the three histories.

|Policy|Bad accepted / invalid [95% interval]|Invalid / fully accepted|Valid rejected / valid|False positives / negative edges|Correct / admitted edges|Locally unsupported / selected|
|---|---|---|---|---|---|---|
|V0 all-candidate local model|59/109 [49.8–58.8%]|59/109|3/53|81/139|56/137|50/90|
|V1 flat anchors|107/109 [95.5–100%]|107/160|0/53|133/139|61/194|58/91|
|V2 structured signatures|80/109 [72.3–74.3%]|80/128|5/53|80/139|48/128|79/127|
|V3 selective local model|43/109 [30.6–49.0%]|43/89|7/53|50/139|49/99|37/82|

V0 used the same Qwen model as online auditing with shuffled batches of up to eight. V3 screened conflicting merge signatures, chose likely records and up to four backups, and allowed at most two batches of twelve in one wave. Unchecked candidates could not enter the audited pool. Consequently some reductions in erroneous acceptance reflect less opportunity to accept anything. V1 and V2 compare proposed facts against candidate text only. They cannot independently ground an atom by matching it to itself. The blind reviewer found local support insufficient for 82 of the 139 generated atoms, and six more were uncertain. In 114 of 139 cases the model's cited turn number matched the ordinal position of the atom, a possible source-indexing issue requiring separate testing.

|Policy|Calls|Input / output tokens|Sum request seconds|Stored tokens summed|Rows missed|
|---|---:|---|---:|---:|---:|
|V0|25|35,609 / 882|50.77|4,629|26|
|V1|0|0 / 0|0|4,828|0|
|V2|0|0 / 0|0|5,391|7|
|V3|16|26,035 / 677|23.58|4,213|43|

V3 cut request count by **36%** and audit tokens by **26.8%**, with 17 additional missed operational rows. V1 and V2 together used a shared 15.91 ms pass for both signature types. The timing column sums provider call durations and excludes that CPU work. The different job schedules and overlapping requests preclude a causal wall-clock speedup estimate. The [independent results](expert/metrics.csv) and [comparison against V0](verifier/metrics.csv) illustrate judge dependence. V3 edge precision was 49/99 against blind labels versus 87/107 on the separately filtered V0 reference. Reusing V0 as its own truth would give it perfect agreement by definition.

**Dense check.** On conv-41 session 1 the four proposed merges claimed nine edges. Checking each against all 15 targets increased this to 60. The dense request used 5,686 input and 82 output tokens in 2.67 seconds. The local V0 run covered the four merges plus 15 atoms, 24 total edges, using 3,516 input and 96 output tokens in three calls. There was no separately timed local merge-only batch. The dense judgment allowed n1, n2 and n3 on c1, which mentions the road trip and kickboxing. It incorrectly credited Maria's volunteering and yoga and missed John's kickboxing. It admitted no edges for c4, although the school repair and modernization details appear there. Local V0 admitted n10, n11 and n12 for c4, adding unsupported personal involvement. Checking a larger universe changed both context and outcomes. The single case gives no reliable accuracy estimate.

## Six concrete decisions

Selected passages are quoted from [the stored states](PILOT.md). Source IDs refer to [conv-41](inputs/conv-41.json). The final failure concerns an additional assertion outside the blind first-assertion sample.

|Outcome|Source passage|Stored passage|Interpretation|
|---|---|---|---|
|Supported, JS B S1|D1:2 “Just got back from a family road trip yesterday”|“17 December, 2022 John returned from a family road trip yesterday.”|The report date preserves the return day.|
|Supported, B1 F S2|D2:25 “I made some peach cobbler recently, it was great.”|“Maria made peach cobbler recently.”|Preserves baker, dish and relative time.|
|Supported, C2 B S3|D3:7 “We're brainstorming some to help underserved communities get access to education, mentorship, job training, and resume building.”|“John and the group are brainstorming initiatives to provide education, mentorship, job training, and resume building for underserved communities.”|Preserves project status and all four services.|
|Attribution, C2 B S1|D1:13 Maria says “It must have been great to be involved.”|“John feels involved in school improvements.”|The merge substitutes a feeling attributed to John for Maria's speculation.|
|Event time, JS B S2|D2:1 on December 22 “I donated my old car to a homeless shelter I volunteer at yesterday.”|“Maria donated her old car to a homeless shelter she volunteers at on 22 December, 2022”|The event was December 21. The incorrect explicit date passed verification.|
|Unsupported elaboration, B2 B S3|D3:11 “Especially after I failed the military aptitude test recently, I've been feeling a bit stressed out.”|“expressing stress and uncertainty about his future path.”|Stress is explicit. Uncertainty about his future is added.|

## Reproduce the analysis

Run from the experiment directory. This offline command reads the archived pilot versions, the nine JS parent states, paired alternatives, reviewer labels, policy decisions and pilot summaries. It verifies the replayed pool hashes, counts the exact serialized states and checks the comparison metrics against the independent stored labels. The generated log includes source evidence and token calculations. No generation or model-based review is repeated.

```bash
cd ~/locomo_compaction
.venv/bin/python prefix_stats.py > prefix_stats.log
```

See [prefix_stats.py](prefix_stats.py), [the verification log](prefix_stats.log), [the review procedure](expert/README.md), [per-request usage](pilot/usage.csv), [per-policy costs](verification_cost.csv) and [pilot transitions](pilot/transitions.csv) for the full audit trail.
