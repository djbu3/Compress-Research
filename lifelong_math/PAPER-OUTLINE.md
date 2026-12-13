# When storing more complete evidence yields less retrievable evidence

**Proposed format** — empirical and mathematical study of memory evaluation. A submission would require the independent review and chronological validation described in the [scale plan](SCALE-PLAN.md).

## Abstract draft

Conversational memory policies often try to retain related material together. We investigate whether improving joint retention increases the probability of delivering every necessary premise under a context budget. Under fixed rankings we separate the change into joint survival, compulsory context consumption by other hits in target groups and a shift in remaining competition. An exact Boolean evaluator handles alternative witnesses and contradictory records. Date sharing improved expected complete support on exposed LoCoMo histories. On clock-eligible LongMemEval-S, sharing raised exact marked-message preservation by 1.24 percentage points while reducing fixed-order retrieval at 256 tokens by 1.48 points. An article-level intervention on previously unopened HotpotQA data produced opposite retrieval effects across strata predicted before inspection. A chronological compression comparison favored existing simple selection over new optimization surrogates. The evidence supports separate measurement of survival and delivery. Benchmark annotations and AI reader judgments limit semantic claims.

## Argument and figures

1. **Task and estimand.** Draw the state transition, hidden demand, query-time ranker and audit-only graph. Show strict storage, expected storage and delivery cost as distinct constraints. Include the three-record counterexample.
2. **Theory.** Derive the signed mixed difference and the equal-count threshold as standard consequences. Give the prefix decomposition, uniform area formula and partial-budget convex-order argument. Credit prior probabilistic ranking and joint reliability. Explain why arbitrary answer routes require negative transitions. Include complexity and exact enumeration checks.
3. **Identification.** Randomize dependence at fixed marginals. Freeze scores, then change only corpus statistics. Figure 1 uses the cumulative distributions of competitor load. Figure 2 uses the [offline explorer](EXPLORER.html) with the actual confidence intervals and the predicted leading and nonleading split.
4. **Evidence.** Compare the three corpora with separate units and denominators. State when the LongMemEval reversal was discovered, when the fixed controls were added and when the HotpotQA source was opened. Report the unsuccessful round-robin remedy and the weak transfer of the strict-cap predictor.
5. **Practical meaning.** Plot capacity against complete preservation and delivery using [matched costs](tables/matched_frontiers.csv). Attribute losses to missing writer support, missed admission, later loss, conflict and failed retrieval. A separate panel compares singles and pairs against stored misses that remain available to rescue.
6. **Boundaries.** Audit correction sensitivity, dynamic ranks, weak candidate generators, finite histories, query drift and dependence on annotation. Keep pooling and pair-pruning experiments in appendices unless they yield a separate validated contribution.

## What a reviewer should challenge

* Could a complete-evidence metric reflect annotation artifacts? Yes. A small AI review can reverse close policy orderings. A blinded human audit of complete and alternative support remains essential.
* Is the algorithm new? The generating function follows [prior ranking work](https://people.iiis.tsinghua.edu.cn/~jianli/paper/vldbj-ranking-final.pdf#page=10). The strongest prospective claim is the generalization of an observable interference mechanism. Benchmark gains alone cannot establish theoretical novelty.
* Is the comparison realistic? The expected-size intervention can violate hard caps. The chronological policies pay real capacities but change selection probabilities. They do not inherit the Bernoulli theorem. A new, independently tested semantic writer is still missing.
* Could the explanation be tautological? The accounting identity is exact by construction. Sign predictions on previously unopened evidence strata, the failed retrieval remedy and the separate dynamic-rank test supply empirical content. An independent conversational test with forecasts made without test labels remains the decisive control.
