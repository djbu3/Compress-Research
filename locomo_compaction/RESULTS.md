# What fits in 1,000 tokens on LoCoMo?

**Use the one-call, two-paragraph digest (B1p) if a 1,000-token ceiling is mandatory and a rough summary is useful.** It had the highest average capped QA score and the lowest maintenance token count. It changed the memory on 171 of 202 updates and stayed within the cap on all 202. Treat exact dates, intent and attribution with caution. It fully preserved only 11 of 126 sampled facts and the reader abstained on 796 of 1,155 ordinary questions. **No tested method qualified for dependable factual recall under this cap.**

**Without a hard ceiling, use the direct patch (B1) for routine QA.** It scored 27.71 F1 with 6,912 stored tokens on average. If preserving exact facts matters more than reader performance and storage, joint generation plus greedy selection (JG) recovered 77 of 126 targets, compared with 57 for B1. JG took 14,071 stored tokens and 2.55 times the maintenance tokens. More than half its endpoint tokens matched copied fallback dialogue. This result supports a tradeoff between preservation and cost. It gives little reason to pay for dual pricing.

[Complete results](eval/TABLES.md) · [Offline trace explorer](EXPLORER.html) · [Pilot records and matrices](PILOT.md) · [Controlled ablations](ABLATIONS.md) · [Reproduction](README.md) · [Executed commands](commands_run.txt)

## Final comparison

Every row below covers the same seven complete histories, 202 chronological updates and 1,489 single-question calls. B enforces the hard cap. F prioritizes preservation and allows overflow. B1 uses a history and current list in B and edits a persistent list in F. B1p rewrites history and the current session as two paragraphs after the first session. JG generates atomic statements and compressed alternatives together, then uses a greedy selector and one bounded audit wave. All five finalists have one generation call per update.

|Track and method|QA F1 ×100, categories 1–4|Adversarial abstention %|Full facts|Unsupported claims¹|Mean end tokens|Mean end bytes|No change /202|
|---|---:|---:|---:|---:|---:|---:|---:|
|B · B1 list|9.12|96.97|11/126|3/26|998|4,332|156|
|B · B1p digest|**10.29**|94.09|11/126|3/14|**813**|3,835|31|
|B · JG greedy|3.79|98.33|7/126|0/28|987|3,627|34|
|F · B1 patch|**27.71**|89.62|57/126|2/25|6,912|31,102|0|
|F · JG greedy|26.62|88.47|**77/126**|0/24|14,071|54,983|0|

¹ First testable assertion of each sampled record, pooled over determinate claims. Nine unclear and two excluded cases are omitted. A digest paragraph may have many untested claims. Zero observed errors leaves substantial uncertainty. QA and abstention are means across conversations. High adversarial abstention can accompany poor ordinary QA. The JG capped reader declined to answer 1,023 of 1,155 ordinary questions. A reader that always said “not mentioned” would score 100 on category 5 by construction.

|Track and method|Generation tokens in + out|Audit calls|Audit tokens in + out|Total tokens/update|Update p50 / p95 seconds|
|---|---:|---:|---:|---:|---:|
|B · B1|406,589 + 215,671|0|0|3,080|82.60 / 168.64|
|B · B1p|338,321 + 134,563|0|0|**2,341**|71.47 / 142.75|
|B · JG|449,657 + 89,804|221|341,570 + 9,281|4,407|**66.08 / 99.93**|
|F · B1|914,256 + 57,073|0|0|**4,809**|**31.26 / 77.07**|
|F · JG|1,804,053 + 96,098|340|564,368 + 15,161|12,276|74.92 / 128.22|

These are observed times under concurrent load. Capped JG had a faster p95 than the digest even though it processed more tokens. It generated fewer output tokens. The experiment did not isolate the effects of scheduling, prefill, prefix reuse and decoding. The two direct methods used no online semantic verifier. Every failed proposal, discarded output and shared logical request is charged.

### What the intervals allow

The [frozen decision record](dev_manifest.md) used margins of two percentage points for QA, five for full retention and five for unsupported assertions. The 95% intervals below resample seven whole histories in pairs 2,000 times with seed 17. They are descriptive, conditional on this model run, the sampled facts and the reviewers. There is no multiple-testing correction. Positive differences favor the first method on QA and retention. A positive unsupported difference is harmful. Unsupported rates in paired comparisons weight each conversation equally. The claim fractions in the headline table pool individual sampled claims.

|First method minus second|QA difference in points|Full retention difference|Unsupported difference|
|---|---:|---:|---:|
|B · B1p minus B1|+1.17 [−0.44, +3.00]|0.00 [−6.35, +7.14]|+7.14 [−14.29, +29.76]|
|B · B1p minus JG|+6.49 [+4.37, +8.06]|+3.17 [−3.97, +9.52]|+19.05 [+4.76, +35.71]|
|F · B1 minus JG|+1.09 [−1.42, +3.78]|−15.87 [−24.60, −6.35]|+9.52 [0.00, +19.05]|

- **B1p meets the QA margin against B1.** Superiority over B1 remains uncertain. The digest led in five of seven conversations. Its QA ranged from 6.14 to 15.54. It tied B1 in full facts and retained 75 partial targets versus 50, yet fully recovered zero targets in three histories. Both the full-retention and unsupported gates against B1 are **INCONCLUSIVE**. All three identified unsupported B1p claims involved dates. Its lower cost and more frequent updates make it the provisional summary choice.
- **JG fails the capped QA margin** against both direct methods. Its 3.79 score was below both on all seven histories. Choosing B1p instead of JG reduced charged tokens by 46.9% relative to JG. Faster capped JG latency and fewer observed unsupported assertions do not offset its QA deficit for the stated use.
- **F depends on the objective.** B1 met the QA margin against JG but missed the retention margin. JG led in full retention by more than five points at both interval endpoints. Its QA difference versus B1 crossed the allowed loss threshold. Neither method fully preserved the panel. The original expensive service was unavailable, so the legacy cost and p95 gates remain **BLOCKED**.

See [paired differences by history](eval/paired_by_conv.csv), [paired QA by category](qa/eval/eval/qa_paired.csv), [fact intervals](blind/eval/paired.csv) and [all 35 trajectories](eval/all_metrics.csv). The full tables also provide pooled QA, uncertainty on absolute means, worst cases and raw counts.

## Where the information went

All **606/606** capped commits passed exact re-tokenization of the full state. Full preservation through a chain was never achieved. Among JG's 167 usable capped updates, provisional full coverage fit 21 times. After screening and the one audit wave, just three fit. Of 10,254 row appearances, 2,303 were absent from final greedy selections. Of those omissions, 1,455 were current rows with **no admitted candidate** covering them. The remaining 848 had eligible alternatives but were omitted under budget, including 427 current and 421 historical rows. Historical rows repeat across updates. Each row may describe several facts. These counts cannot estimate lost unique source facts.

An [offline exact solve](eval/closed_pool.csv) on the same final edges certified identical row count and cost on all 167 B matrices and all 188 F matrices. Every final integer solve reached optimal status with zero reported gap, including the partial continuation where full cover was impossible. In F the relaxation used a nonbinding budget. The [full solve logs](eval/closed_pool_solver.jsonl) preserve every attempt, bound and selected ID. The extra CPU runs did not affect the committed memories. In 162 capped matrices at least one row had no eligible representation, so replacing greedy alone could not restore complete coverage there.

To understand the preservation result, an [offline check](eval/source_matches.csv) matched exact final lines against dated turns appended in earlier fallbacks. In F, **51,675 of JG's 98,500 endpoint tokens** matched those turns, compared with 2,016 of B1's 48,381. For JG, [36 of 77 full recoveries](eval/positive_evidence.csv) cited only such lines and four more cited a mixture. The 37 remaining recoveries cited only other lines. This association does not estimate the counterfactual score without fallback.

|Track and method|New facts on final update|Previously held facts surviving|Temporal targets|Modality targets|Early / middle / late, each of 42|
|---|---:|---:|---:|---:|---:|
|B · B1|1/21|10/10|3/51|4/43|8 / 1 / 2|
|B · B1p|2/21|9/10|3/51|5/43|3 / 5 / 3|
|B · JG|2/21|5/5|2/51|2/43|3 / 2 / 2|
|F · B1|13/21|44/44|18/51|24/43|17 / 21 / 19|
|F · JG|10/21|67/67|27/51|29/43|27 / 27 / 23|

These are strict whole-memory entailment counts. The [subsets](eval/fact_subsets.csv) overlap. In the reverse check, the eight unsupported assertions included four timing errors, three changes of modality or action status and one attribution reversal. Negation and quantity had only three and five reference targets. No capped method fully recovered any of those eight flagged targets. This does not mean every omission was a negation or quantity error. Attribution had no dedicated source-panel denominator.

## How to interpret preservation

Neither approach reached full preservation. JG charged one row per historical line, even if that line contained several propositions. Atoms in the current session were model descriptions with cited turns. JG's initial call also generated merge alternatives. In JS and C2 the LP priced that provisional matrix. Greedy used newly covered rows per measured incremental line cost. Screening removed clear conflicts, then one bounded audit wave allowed up to two batches of twelve. The final pool admitted only passing edges or exact identity of unchanged historical lines. Fallback for a failed joint output or direct proposal retained the previous state and appended whole dated source turns where possible. When an F matrix failed, JG preserved admitted content and added dated excerpts for uncovered turns without crediting those excerpts as audited coverage. The B version used uniform maximum coverage, greedy in JG and integer optimization in JS, then enforced the exact token limit.

In F, JG had audited full cover in 20/202 updates. It lacked cover in 168 and had 14 invalid joint outputs. Among the 20 covered updates, only two of the selected states fit 1,000 tokens. In B, JG covered the complete operational matrix in 3/202 updates. It used lossy coverage 164 times and the invalid-output fallback 35 times. The 164 partial selections missed 2,303 operational rows including 1,882 current rows. A different feasible wording could exist. These results do not prove a general storage lower bound. Direct methods have no matrix certificate.

The direct B1 cap prompt produced 164 oversized proposals in 202 updates. Its fallback appended a complete turn on only eight of those occasions. B1p exceeded the cap 43 times and appended on 12. The frequency of unchanged state helps explain why keeping nearly all previously acquired target facts is compatible with poor final recall and poor acquisition.

The broadest offline check is the frozen independent [source panel](ledger/README.md). Each history contributed six targets per chronological third, including three from the final update. Only full entailment counts. Historical survival uses the preceding state's recovered targets. Other full-chain intervals were not independently judged. Elementary dates, relative time, names, intent and qualifiers matter. An earlier report of a recurring attitude can satisfy a later undated target, so measured acquisition is recoverability of the designated panel, not necessarily newly learned content.

Reviewers were separate Codex agents, with one reviewer per conversation and arm identity hidden. Formatting can suggest a method. They supplied line references for full recoveries and checked the first testable assertion on up to four sampled endpoint lines against source history. This sample is thin, especially for a two-paragraph digest. No human gold labels or duplicate adjudication were available. For example, the reviewer credited eagerness to hike with dogs as evidence of looking forward to a trip with a dog in conv-44. That borderline judgment was kept. The [A](blind/eval/reviewer_A/REVIEW.md), [B](blind/eval/reviewer_B/README.md) and [C](blind/eval/reviewer_C/REVIEW.md) notes document prior exposure, effort and uncertainty. Unmetered Codex review is separate from all measured Spark calls.

## Six endpoint examples

The positive cases below are independent memory checks. The failures came from the reverse audit. The [retention rows](blind/eval/fact_audit.csv), [claim checks](blind/eval/claim_audit.csv) and [session files](inputs/) provide full passages. Dates in stored lines ordinarily indicate a report and do not automatically date an event.

|Outcome|Source|What persisted|
|---|---|---|
|B1 capped retained the result and time|conv-43 D5:2, “Last week I had a crazy game … We won it by a tight score.”|“9 August, 2023: John confirms winning tight game last week”|
|JG capped retained relative time|conv-44 D28:1, “Last Friday I took my fur kids to the pet salon”|“22 November, 2023 Audrey took her dogs to the pet salon on Friday”|
|JG capped retained a collaboration|conv-50 D10:12, “I've been working on some cool music collaborations with Japanese artists”|“7 July, 2023 Calvin is working on music collaborations with Japanese artists.”|
|B1p invented a precise day|conv-42 D1:3, on January 21, “I won my first video game tournament last week”|“18 Jan 2022: Nate wins first CS:GO tournament”|
|B1 capped converted intent into completion|conv-49 D1:4, “decided to get it repaired and sell it”|The car “was repaired before being sold.”|
|B1 capped reversed the gift|conv-50 D4:24–27, Calvin received a necklace and showed it to Dave.|“Calvin gifted Dave a diamond pendant necklace from another artist”|

## Why the extra stage was pruned

The [pilot](PILOT.md) and [controlled tests](ABLATIONS.md) isolate mechanisms. C2 retained more capped pilot targets than JS (32 versus 23 of 103), but used 721 versus 506 stored tokens and lost on the nine early QA questions. B2 doubled the direct generation calls with no pilot QA gain. The pilot was repeated after malformed audit replies. The failed version is archived separately.

On nine identical Stage 1 inputs, lexical topic grouping S2, individual pricing D2 and group pricing C2 each generated 18 actual alternatives under the same allowances. C2 missed 45 of 243 operational rows compared with 44 for S2 and 43 each for D2 and JS. It used 4,122 total stored tokens across updates versus 4,301 for S2, 4,120 for D2 and 4,213 for JS. Relative to JS, the 91-token aggregate reduction cost 5,980 additional maintenance tokens. The trials used token overlap weighted by inverse document frequency for relatedness, with prices used only for ranking. They cannot isolate the effect of showing numerical prices to the model. No conditional trigger was established.

Exact selection matched greedy's cost and row count on all nine common prefix matrices, all 57 usable capped development matrices and all 167 usable capped evaluation matrices. Only 65 of the latter 167 selected identical sets. This is a fixed-matrix diagnostic. Different ties, model responses and histories can change future QA. No seven-history end-to-end JS or C2 comparison was run.

V3 cut verification tokens by 26.8% (36,491 to 26,712) and requests from 25 to 16 against V0 on the nine frozen pools, with 17 more missed rows. Against independent blinded local review, V3 still fully admitted 43/109 invalid candidates and only 49/99 admitted edges met the combined source-and-coverage criterion. V1 flat tags admitted 107/109 and V2 structured signatures 80/109. The all-candidate Qwen reviewer also made errors. Many candidates had incorrect source pointers, so this local test and the whole-history endpoint claim test have different denominators and meanings. No speedup against the unavailable legacy service can be claimed.

## Experiment record and cost accounting

### What ran

The companion file was unavailable separately. I used the identical launch assignment reproduced in Section 14 of the [supplied handoff](handoff.md). I worked in an isolated directory. The current [project inventory](inventory.md) describes the pinned kernel and missing historical runner. Both the supplied examples and the upstream kernel checks passed all 18 teaching states. Those are arithmetic tests only.

|Phase|Execution|Evidence|
|---|---|---|
|Three-session pilot|conv-41, B1, B2, JS, C2 in B and F. The corrected run had 24 transitions, 36 attributed generation calls, 19 audit calls and 72 early QA responses.|[All pilot sessions](PILOT.md) and [pilot scoring](ABLATIONS.md)|
|Matched development tests|Nine common inputs on 41, 26 and 30 with live S2, D2 and C2 proposals. Also tested V0–V3, matrix replay, local versus dense review and challenge cases.|[Paired evidence](paired/paired.csv), [verification mistakes](verification_errors.csv) and [challenge](challenge.csv)|
|Full development histories|conv-26 and conv-30, 19 sessions each. B1, JG and JS in both tracks, plus B1s and B1p in B. 16 trajectories, 304 updates, 2,432 answers.|[Development tables](dev/TABLES.md) and [finalist choice](selection.md)|
|Frozen comparison|conv-42, 43, 44, 47, 48, 49 and 50, from first to last session. 35 trajectories, 1,010 updates and **7,445/7,445** attempted answers. No history or question excluded.|[Lock file](frozen_evaluation_manifest.json), [transitions](eval/transitions.csv), [predictions](qa/eval/) and [audit](blind/eval/)|

The three-session pilot had 103 source targets and only nine answerable, nonfuture questions per arm. The seven comparison histories each supplied 18 targets. Never pool those samples. Only the last two states of each complete chain were judged independently. The full conv-41 history was reserved for development and only its first three sessions were run. The current run kept conversations separate, but all ten appeared in earlier work. **These results are retrospective.** No claim of performance on unseen histories follows.

The frozen controls were informed by both runs and failure modes. The capped B1 prompt changed after the pilot. The short list version B1s fell to 7.78 QA and triggered 27 fallbacks in 38 updates. B1p reduced fallbacks on development. B1 remained on the comparison panel because it led capped development QA at 9.58. The two direct development history reviews finished around the start of the final run and were not used to change the frozen choices. JG and JS differed by less than 0.4 QA points in each development track. Small matched samples and changes in model outputs with identical prompts limit causal interpretation.

### Data, prompts and memory boundary

- **Data and scorer.** Maharana et al., ACL 2024, [LoCoMo release](https://github.com/snap-research/locomo/tree/3eb6f2c585f5e1699204e3c3bdf7adc5c28cb376) at `3eb6f2c585f5e1699204e3c3bdf7adc5c28cb376`. The exact data and task_eval/evaluation.py hashes are in [data_manifest.json](data_manifest.json). The adapter suppressed an unused BERTScore import and logging, and supplied empty missing answer fields on 444 adversarial rows to allow the upstream branch to run. The [scoring notes](QA_PROTOCOL.md) document the category-specific stemming and matching rules. The use of benchmark dialogue and derived outputs is covered by [CC BY-NC 4.0](offline/upstream/LICENSE.txt).
- **Input.** The text release yielded 272 sessions, 5,882 turns and 1,986 QA items across ten conversations. I excluded 1,226 captions and all supplied annotations from the writer. It received its exact prior text, current dialogue and configuration. No questions, benchmark evidence, historical ledger, or lookups into discarded text were available through its interface. Directory separation and schema checks enforce this in code. There was no separate OS sandbox between modules. The reader received P6, one question and the entire stored memory.
- **Storage.** UTF-8 lines including dates and final line feeds were measured together with the pinned tokenizer. There is no persistent signature or vector index. Temporary line numbers, proposal evidence, prices and audit labels are research logs outside memory. A later transition cannot recover a dropped line from the logs. Line and byte accounting, the separate text diagnostic and per-step timings are in the transition CSVs.
- **Model.** Qwen/Qwen3-4B-Instruct-2507-FP8 at `8591804019c8b22094c3b5b4454e0edc05dffc98` on one personal DGX Spark GB10. The constructor, online verifier and answerer used the same weights with separate prompts. vLLM reported `0.1.dev19754+g3a0914114`, seed 17, temperature zero and context length 32,768. The [model manifest](model_manifest.json), [weights and tokenizer hashes](model_hashes.txt), [prompt manifest](prompt_manifest.json) and [frozen code digests](frozen_evaluation_manifest.json) resolve exact versions. The pilot and development directories contain their own snapshots. Actual prompts and original responses accompany each update. No paid inference API was called.
- **Limits.** One joint call could emit 24 atoms and eight merges in 1,450 decoded tokens. The optional second call could emit two proposals in 420 tokens. V3 allowed at most 24 candidates, two calls of at most 384 tokens in one wave, with no retry. Direct calls had ceilings of 1,580 B or 1,800 F. V1 and V2 made no model calls. The answer cap changed from the 64-token development default to 192 for all final methods before any final inference, as specified in the lock file. Every question was asked individually.

### Wall time and operating cost

The pre-run projection was 1,549 maintenance calls and 4,371,901 input plus 682,870 output tokens. The actual final comparison used **2,809.58 seconds** of elapsed maintenance time with 35 chains running concurrently on the same server. Sessions inside a chain were serial. The timer for one update covers construction through committing text, including local work and service waits. Research file writes and offline assessment are separate. The question batch used **430.35 seconds** at up to 32 workers. The two timed phases sum to about 54 minutes, excluding startup, preparation, intermediate validation, development, packet preparation and review.

|Final panel accounting|Calls|Input tokens|Output tokens|
|---|---:|---:|---:|
|Attributed generation|1,010|3,912,876|593,209|
|Attributed online verification|561|905,938|24,442|
|All maintenance with no exact research reuse|1,571|4,818,814|617,651|
|Actually submitted maintenance|1,538|4,777,007|611,657|
|Separate endpoint QA|7,445|36,325,027|101,963|

The attributed totals are a **cold-cache token estimate**, counting every input position and charging a logical call even when two arms made the same request. They include 33 reused calls. The server enabled prefix caching. The timings are observed under that setting. There is no cold-cache latency estimate. Tokens combine input and output as an accounting measure. They are not a dollar cost or GPU time. The review of 173 development proposals took about 79 seconds, the final source panel preparation about 164 seconds and the three concurrent final reviews about 186, 219 and 157 seconds, respectively. These are documented work intervals. Codex review token charges, power use and incremental monetary costs were unavailable.

The QA denominator per arm was 208 multi-hop, 231 temporal, 75 open-domain and 641 single-hop questions, plus 334 adversarial questions. Four answer truncations and five invalid JSON answers received zero without retry. As a [sensitivity check](qa/eval/diagnostics.csv), assigning zero to every answer longer than 64 tokens would give B1, B1p and JG capped scores of 8.83, 9.95 and 3.63. F scores would be 26.29 and 25.23 for B1 and JG. The ranking is unchanged. This was arithmetic on saved outputs, with no new inference.

### Failures and unrun work

- **FAILED and preserved.** The initial server option was unsupported. A subsequent FP8 launch failed on the DeepGEMM path. The working [launch script](launch.sh) disables that kernel. Both startup logs remain. The first pilot's malformed judgments are in [pilot_format_failure](pilot_format_failure/). The corrected pilot still had one discarded, truncated C2 second stage. One B1p development request failed in conv-30 session 12. I retained the fallback and continued at session 13.
- **Final run completed with errors.** The [failure log](eval/failures.jsonl) includes lossy outcomes. Of 1,010 updates, 446 contained at least one error flag. Two F direct calls hit their length ceiling. No final transport failures occurred. The audit limit was reached in four B and 19 F joint updates. Thirty-five B and 14 F joint outputs lacked a valid atom list or turn reference. B1 and B1p oversize counts describe attempted outputs. No oversized B state was committed. The isolated server was stopped after answering. The model remains cached on the Spark.
- **BLOCKED.** The historical E01–E03 runner and legacy service were absent from the current repository and available local artifacts. The older handoff numbers were not paired with these results.
- **NOT RUN.** Full seven-history B2, JS and C2 were pruned after the pilot or development. There was no dedicated conditional Stage 2 trial, numerical-price prompt contrast, learned embedding, stored-signature variant, 1,500-token chain, multi-seed confirmation, independent benchmark, exhaustive human review, or model training. These follow-ups were deferred because of the large capped quality shortfall and the weak evidence for additional generation. No learned teacher or universal storage limit is established.
- **INCONCLUSIVE.** A stronger reader or verifier, different prompt, larger context budget or a different tie policy might change the outcome. Only current atoms could be merged in JG's first call. JG had no extra proposal stage, so it never merged across sessions. Direct rewriting had greater freedom to integrate history. These comparisons apply to the implementations tested.

## Smallest useful next test

The highest-priority uncertainty for using B1p is unsupported specificity. On the saved outputs, expand the blind audit to equally many individual claims per method and history, stratifying by report date, event date, intent and actor. Include later claims inside paragraphs and use a second independent adjudicator. This requires no new construction. If changing the writer next, compare the current digest with one explicitly preserving approximate time and intended actions on the two development histories at the same one-call budget. Keep the present QA reader, cap and frozen targets. The benefit of that change is a hypothesis.

For the joint method, first repair source pointers on the nine development inputs. A reviewer found that 114 of 139 atom citations matched the atom's ordinal position. Require a short literal source quote and resolve it deterministically within the current session, then repeat the same local audit. Test support and new acquisition before spending another call on dual-guided merges. No such repair was used in the reported measurements.
