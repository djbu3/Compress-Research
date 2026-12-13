# Natural-language transfer audit

**The frozen policy failed the transfer criterion.** Both MuSiQue estimates favored it over BM25, but both paired intervals included zero. LoCoMo showed gains over BM25 and substantial losses when the same intervention was applied to dense scores. There is no evidence here for deferring date matching. Keep the previous retrieval controls and avoid scaling this policy on these results.

The [freeze](../FINAL-LOCK.md) and [plan](PLAN.md) required positive lower bounds on *both* MuSiQue endpoints and consistent improvement on LoCoMo. All differences below are policy minus comparator, in percentage points. Intervals are paired 95% percentile bootstraps with 10,000 draws and seed 200617. The sampling units are questions on MuSiQue and histories on LoCoMo. Shared question components and just seven histories limit inference. Intervals are unadjusted for multiple comparisons.

## MuSiQue-Ans · 256 reserved question pools

Success requires all marked paragraphs in the returned prefix. The 512-token prefix stops before the first overflow. Top five has no token cap. Wins and losses count questions against BM25.

| Primary endpoint | BM25 | Policy | Wins / losses | Difference [95%] |
|---|---:|---:|---:|---:|
| Top five | 50/256 (19.53%) | 56/256 (21.88%) | 20 / 14 | +2.34 [−2.34, +7.03] |
| 512 tokens | 30/256 (11.72%) | 39/256 (15.23%) | 18 / 9 | +3.52 [−0.39, +7.42] |

* The immediate-date control differed in just 2 of 256 full permutations and gave identical complete outcomes at every cut. The two modes change both the first-step ISO-date bonus and whether residual digit tokens score. A tie leaves the temporal mechanism unresolved.
* Against BM25 plus stemmed length-normalized overlap alone, adding navigation gained +7.42 [4.30, 10.94] at five and +4.30 [1.17, 7.81] at 512. That control scored below plain BM25. Against the simpler one-step lexical neighbor control, differences were −0.39 [−5.08, 4.30] and +0.78 [−3.52, 5.08].
* Marked evidence fit 512 tokens in 210 pools. The policy recovered 36/131 two-mark, 2/88 three-mark and 1/37 four-mark cases. BM25 recovered 28, 2 and 0 respectively. Thus eight of the nine net gains came from two-mark cases. Mean delivered length was 3.99 paragraphs versus 3.58 for BM25, using 432 versus 435 tokens. Fractional recall fell slightly from 47.62% to 47.33%.
* Secondary results varied by cutoff. At 256 tokens the policy rose from BM25's 2.73% to 6.25% (+3.52 [1.56, 5.86]). At ten paragraphs it fell from 44.92% to 39.45%. Random order reached 3.52% at five and 1.56% at 512.

Each preselected pool contained every marked paragraph by construction. All marks agreed with decomposition indices, with no duplicate visible documents within any pool. Two pools had fewer than 20 documents. The [release and mirror checks](README.md#new-musique-ans-check) establish the source and limitations. A marked route can omit alternative valid evidence. This measures retrieval on question-specific pools, with no independent semantic or lifelong-memory test.

## LoCoMo · retrospective history means

The same 1,001 positive questions were graded on each state across seven previously exposed histories. Full is complete conflict-free evidence in the entire state. Other scores are percentages at **256 retrieved tokens**. Policy uses the supplied base score plus overlap and a walk beginning at a matching capitalized term. E5 denotes cached singleton embedding scores. Pair CE reranks the top 32 BM25 adjacent same-date pairs using cached MiniLM predictions and deduplicates records.

| State | Stored tokens | Full | BM25 | BM25 + policy | Change [95%] | E5 | E5 + policy | Pair CE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Event | 5,711 | 64.98 | 36.08 | 39.36 | +3.28 [1.44, 5.20] | 49.12 | 39.94 | 47.28 |
| Atomic | 10,495 | 80.14 | 40.36 | 43.50 | +3.14 [1.93, 4.19] | 53.99 | 44.63 | 54.59 |
| Raw | 19,217 | 99.54 | 41.84 | 43.79 | +1.95 [0.77, 3.18] | 48.47 | 42.22 | 63.08 |

Immediate date matching gave the same individual complete outcomes at 256 tokens for all three states. Overlap alone reproduced every event and atomic outcome. On raw it won three cases and lost two against the policy, giving a policy difference of −0.13 [−0.88, 0.41]. Thus the lexical gain does not establish a navigation gain. E5 plus policy lost 9.18, 9.36 and 6.25 points respectively relative to unmodified E5. BM25 plus policy also lost to Pair CE on every history for every state. Earlier event and atomic rates of 51.76% and 60.28% used a different shortlist (pair96). The 17,907-token raw figure used an extra reversible speaker codec. This replay used the common date codec. See the private [writer study](../../writer_loss/RESULTS.md) and [original retrieval tables](../../locomo_discovery/RESULTS.md).

Archived AI reviews allow alternative complete routes and veto a premise if its incompatible group is present. One atomic prefix passed despite a conflict in the full state. Separately, among 334 graded foils, BM25 plus policy delivered support for one atomic foil and none for event or raw. Of 1,489 questions timed per state, 154 were outside both graded groups. No human re-adjudication or new QA took place.

## Cost and integrity

| Single-thread validation | Wall / CPU seconds | Peak KiB | Separate summary wall seconds |
|---|---:|---:|---:|
| MuSiQue | 10.29 / 10.28 | 164,260 | 1.04 |
| LoCoMo | 48.30 / 47.81 | 254,952 | 1.00 |

These are larger validation runs. MuSiQue mean score-plus-order time rose from 0.111 to 0.273 ms per question, excluding pool preparation and index setup (5.79 ms common preparation, 4.58 versus 6.66 ms indexing). LoCoMo BM25 versus policy took 0.058 versus 1.052 ms per event query, 0.083 versus 2.283 ms atomic and 0.073 versus 1.751 ms raw. The replay excludes original generation, encoding and cross-encoder inference. Packed bytes per history averaged 9,620, 15,343 and 27,405 respectively, or 303,654, 682,735 and 515,085 with dense keys. Lexical indexes are rebuilt.

An independent read-only AI audit checked [frozen hashes](freeze.json), selection, MuSiQue prefix boundaries and complete grades against saved token charges and orders, and primary paired estimates, intervals and wins against both sets of traces. All agreed. The original run verified archived dense and pair replay for all 21 state-history combinations. No ranking was repeated during this audit.

[Executed commands](logs/commands.tsv) · [MuSiQue scores](outputs/musique.final.summary.csv) · [Paired](outputs/musique.final.paired.csv) · [Timings](outputs/musique.final.timing.csv) · [LoCoMo scores](outputs/locomo.final.summary.csv) · [Paired](outputs/locomo.final.paired.csv) · [Timings](outputs/locomo.final.timing.csv)
