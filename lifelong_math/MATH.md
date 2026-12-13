# The cost of bringing evidence along

**A write decision can improve the chance that all premises survive and simultaneously increase the cost of reaching them when they do survive.** There are two separate constraints, the bytes available before any question is seen and the cost of the records delivered once it arrives. This note derives a way to separate their effects. [Related mathematics and prior art](papers/PREFIX.md) and the [controlled search certificate](synthetic/CERTIFICATE.md) set the limits of the claim.

## 1. State and task

At report time t a finite stream supplies Xₜ, possibly a session of turns, with speakers and report clocks. An atom is a proposition with arguments, speaker or source, event time or interval, report time when needed, quantity, polarity and epistemic status. A plan and its execution are separate atoms. An atom can depend on several lines. Generated lines need not be atomic or correct.

The writer selects a stochastic transition Mₜ ∼ W(· | Mₜ₋₁, Xₜ). Its persistent random seeds, dictionaries, time stamps, pointers, retrieval keys and adaptation parameters, if any, are part of the deployed system. Record projections are decoded from Mₜ. Arrival evidence cannot be recovered after deletion unless the new input supplies it again. Global trained models and the same fixed software are shared, with their cost accounted separately. A state has serialized token size T, deployed bytes S and maintenance vector U including text generation, verification, encoding and elapsed work. T ≤ C is a hard text limit when imposed. A stochastic analysis can instead constrain E[T] and report dispersion.

Future query q and its latent demand have an unknown joint law conditional on the history. The writer never observes benchmark questions. A retriever R(q,M) orders visible records. For a budget B deliver the longest whole prefix whose summed cost fits. For top k all costs are one. Let Wₐ⁺ and Wₐ⁻ be the documented minimal or sufficient record groups supporting or contradicting a given premise a. With a set Y of delivered records define

    Pₐ(Y) = [some positive group ⊆ Y] × [no negative group ⊆ Y]
    f_q(Y) = max over sufficient routes A of product over a in A of Pₐ(Y).

A missing positive family evaluates to zero. This is a model of the evaluator and inherits its errors. The secondary fraction maximizes average premise support along a route. Unanswerables have no positive target. Define preservation by f_q(M) on all decoded records and delivery by f_q(R_B(q,M)). Seek the nondominated vectors of expected preservation, delivery, −S, −T, −U and negative query work across horizons. A scalar penalty encodes an application's willingness to pay. It cannot identify the whole discrete frontier.

**Failure accounting.** At each step allow only timely routes. A first miss can be an acquisition delay. Never observed complete support, previously complete but lost, and complete at the end partition the timeline. Compare with the uncapped writer to isolate a missing input representation from admission loss. A contradiction is an overlapping flag. A retained proposition can have a poor key (controlled replacement), poor ranking (given a fixed key), or poor joint delivery (e.g. two one-token records both score above every distractor, but B=1). Distortion is a semantic failure requiring a reader. A new contradictory record can remove full credit without erasure, and a prefix hiding it can pass. Avoid an unconditional claim that delivered success is bounded by full success.

## 2. Which operations-research model earns its assumptions?

All examples in this section are analytic. The last column states the evidence needed before using an optimization in production.

| Formulation and variables | Small example and useful structure | Algorithm, breakdown and evidence gate |
|---|---|---|
| Rate–distortion. Choose a channel p(m given h) minimizing mutual information I(H,M) subject to E[1−f] ≤ D, with a fixed demand law. A relevance bottleneck can instead preserve I(M,Y) for a demand variable Y. | For two independent fair facts and zero-error reconstruction of both, at least two bits are needed. A single binary message can identify at most two of four worlds, so complete success ≤1/2. Individual recall can look high. | Finite rate–distortion with fixed decoder costs is a convex channel problem. An ideal code rate does not equal BPE lengths or guarantee entailment, finite-block reachability or decoder latency. Require a measured rate curve under calibrated demand. |
| Minimum cost cover. Choose binary candidates x with Ax ≥ 1, minimize c·x. Maximum coverage adds yₐ ≤ (Ax)ₐ and c·x ≤ C. | a and b cost 2 each. ab costs 3. At C=3 the merge wins only if its support really covers both. | MILP for small pools. Ordinary positive OR coverage is monotone submodular and has the familiar cardinality greedy guarantee. Weak semantic labels and joint demands invalidate that use. Check incidence quality and competition. |
| Hypergraph selection or partition. Each positive demand e earns wₑ zₑ with zₑ ≤ xᵢ for every i in e. Separate passage assignment yᵢⱼ sums to one per fact, with size limits per passage. Penalize edges crossing passages. | Four facts, two slots per passage, weights .8 on ab and .2 on cd. Layout ab/cd keeps both local. Layout ac/bd keeps neither. | Equal item prices already allow densest k-subgraph. Enumerate small sets, use bounded path width for local edges. Multiple alternative witnesses break additive edge accounting. A passage may dilute the key. Require evidence that locality predicts co-demand. |
| Multidimensional knapsack. Maximize v·x with token, key-byte and generation constraints Dx ≤ b. Charge date opening hⱼ with xᵢ ≤ oⱼ. | Records priced (2,9) and (3,1) with values 5 and 4 under (3,2) allow only the second. A token-only solution is infeasible. | Small integer DP or branch and bound. Bytes and tokens are empirically different. Retrieval interference and nonadditive compression break fixed values. Measure all resources first. |
| Column generation. Fractional cover master prices λₐ ≥ 0. A new column j has reduced cost cⱼ − Σₐ Aₐⱼλₐ. | Two unit singleton prices and a joint cost 1.5 give −.5. If one premise is corrupted the reduced cost becomes +.5. | Negative cost justifies an LP step. An inexact generative proposal returning none cannot certify optimality. Require verified competing columns and a gap against greedy. The archive rarely supplied either. |
| Online stochastic control. Action a is a feasible next memory, Vₜ(m) = Eₓ maxₐ [uₜ(a,x) + γ Vₜ₊₁(a)]. Approximate future value only with allowed state features. | At capacity two, a pays .4 today, b pays 0. At t+1 a new c always arrives and bc pays 1. If only one can be retained today, b wins at γ=.9. With c arriving at probability .2 choose a. | Tiny horizon enumeration gives regret. Forecast misspecification and hidden state defeat lookahead. Require held-out continuation value versus myopic controls. |
| Robust optimization. Choose x maximizing min over TV(P,P₀) ≤ ε of P·f(x). | Binary success on mass .7 with a possible failure falls to .5 at ε=.2. A .6 solution falls to .4. If all templates succeed the value stays 1. | Move probability mass from highest reward to lowest. For nonconstant binary objectives this is max(0, nominal−ε), preserving a nominal maximizer. Test heterogeneity or structured uncertainty before adding a robust solver. [Controlled check](synthetic/TV.md). |
| Amortized optimization. Fit gθ(history features) to predict marginal delivered value or a demand vector, train against an oracle, decide under a real budget. | With one observation of demand a, the empirical probability is 1. A uniform two-class prior of mass 2 gives 2/3. If truth is .6 the latter has lower squared error. | Validate out-of-distribution decision regret and work against deterministic shrinkage. A good mean predictor can make the wrong boundary choice. No reference features at runtime. |
| Latent consolidation. Choose a subset of candidate generations with predicted feasible cost and calibrated survival probability. | Spending 4 units to save 10 tokens with probability .3 gives expected saving 3, below the price at unit conversion. At .8 it becomes 8. | Direct cost and coverage regression first. Hidden-state distance alone cannot identify non-generated counterfactuals. Need randomized paired rewrites and an independent error audit. No JEPA training here. |

## 3. Complementarity changes the problem

For nonnegative weights one fixed conjunction per query gives a sum of positive hyperedges and increasing marginal contributions. With two required records a,b the marginal of b at ∅ is 0 and at {a} is 1. OR reverses this comparison. Their mixture need satisfy neither inequality. A top-one retriever ranking an irrelevant new record over a relevant old one even violates monotonicity.

**Greedy can approach zero.** Allow two unit slots, reward ab with 1 and each of c,d with ε>0. Normalize by 1+2ε if these are query frequencies. Singleton greedy takes c and d and obtains ratio 2ε. A two-move search can find ab. Replace the demand with a triple and two-step planning inherits the same problem. No universal approximation claim follows. The [safe screening condition](synthetic/CERTIFICATE.md) uses prefix contraction. Removing an item under fixed pointwise ranks cannot remove another previously delivered item. A pair exceeding the best singleton envelope must therefore jointly contribute inside the prefix. A conflict-free upper envelope is essential. This prunes evaluations, with no claim to improve the optimum.

**Local exact surrogate.** For each currently available ordered set maximize Σ vᵢxᵢ + Σ bᵢxᵢ₋₁xᵢ subject to paid bodies and one header per nonempty date. Adjacent edges stay inside dates. v is density priority times body price plus its seven-token offset, meaning v = priority × (body+7). The signed weight is .5 min(vᵢ₋₁,vᵢ) times (1−2 Jaccard). A DP across each date tracks no purchase, a purchase with previous line omitted, and previous line selected. From the first state taking an item pays its header. Only the third state earns the edge. Skipping keeps the first or goes to the second. Collapse the three maxima at a date boundary. Every feasible choice follows one such path with its exact charge and reward. Induction proves optimality for this surrogate. Time O(nC), O(C) scores plus O(nC) reconstruction codes. Signed reward can be wrong even with exact search. Source [admit.py](src/admit.py) verifies serialization, and [tests/dp.py](tests/dp.py) checks exhaustive optima.

## 4. A control on storage dependence

Give two record indicators Bernoulli marginal p. Conditional on the remaining indicators, replacing independent coins with one coin changes the expected reward by

    p(1−p) [f(11) − f(10) − f(01) + f(00)].

This follows by subtracting the four cell probabilities. Average over the unchanged environment. The bracket equals +1 on AND and −1 on OR. For r necessary records spread across d independent blocks, joint inclusion changes from pʳ to pᵈ. For two equally priced necessary records, p=.5 gives .25 versus .5. OR gives .75 versus .5. With independent block costs w, E[size] = pΣw and Var = p(1−p)Σw². Date headers instead cost h times one minus the probability all associated coins are off. A storage-matched probability must adjust for this. See [lineage.py](src/lineage.py).

With N equal clusters of b records and exactly m chosen clusters, let q=m(m−1)/(N(N−1)), π=(b−1)/(Nb−1) and ρ be within-cluster demand mass. The advantage over sampling mb individual records uniformly is (ρ−π)(m/N−q). This is the law of total probability by whether a pair shares a cluster. The OR advantage changes sign. With 12 records in six pairs and three pairs retained, the threshold is 1/11. This says nothing exact about heterogeneous prices. [Derivation and matched enumeration](synthetic/README.md).

**Rare-admission approximation.** Let f be the actual Boolean support function on blocks. For m independent blocks, if k is the smallest cardinality of an accepting assignment and aₖ the number of accepting k-subsets, Pr(f)=aₖpᵏ+O(pᵏ⁺¹). Expand the finite sum over assignments, each of mass p^j(1−p)^(m−j). If no assignment succeeds, reliability is identically zero. Count distinct accepting block sets, including conflicts. Counting paths can overcount. The leading term is a low-p approximation, not a deployment prediction.

## 5. Single-route retrieval at fixed rank

Fix a total order independent of which blocks survive, with stable ties and positive integer costs. For one uncontested sufficient conjunction, truncate at its last required record. Required records cost V. Other records in this prefix cost W altogether. Of these, F is in blocks also containing at least one requirement. Let r and d have the meanings above. Define three conditional fit probabilities at B.

* I treats all competitors as independent.
* X groups competitors by block, with every competitor coin still independent of the target event.
* J also forces the competitors sharing a required block to be present, so the starting cost is V+F.

The CDF for optional blocks of cost c is the sum of coefficients through the available budget in ∏(1−p+p z^c). Shift by the starting cost. Truncate polynomial multiplication to B for O(B × blocks) work. The change in complete success is exactly

    Δ(B) = pᵈ J − pʳ I
         = pʳ (X−I) + (pᵈ−pʳ) X + pᵈ (J−X).
            background     survival      forced load

The last term is nonpositive by coupling. The first may have either sign at a given B. These are interventions along one path, and allocation of interaction terms depends on the path. If I>0, shared admission wins exactly when J/I > p^(r−d). Forced competitors alone can make J zero. For two unit targets sharing a block with a higher-ranked unit distractor and B=2, p=.5, full survival doubles from .25 to .50, yet delivery changes from .125 to 0. At B=3 it changes from .25 to .50. All three items retained marginally half the time.

**Budget area.** For H ≥ V+W sum Δ over all integer B from zero through H. Since Σ 1{Z≤B}=H+1−Z for any feasible total Z,

    Σ Δ = (pᵈ−pʳ)(H+1−V−pW) − pᵈ(1−p)F.

The background integrates to zero. For r=d shared admission has nonpositive total area, strictly negative for nonzero forced load and interior p. This conclusion is about uniform full-range budgets. At a smaller upper limit h, the background area is always nonnegative. Conditional on other retained costs z, (h+1−z−x)₊ is convex in a given block cost x on [0,c]. The chord upper bounds the function. Expected value therefore increases weakly upon replacing a sum by its equal-mean endpoints 0,c under one coin. Repeat for each cluster. Summation by parts extends the sign to nonincreasing nonnegative budget weights. Two unconstrained unit distractors give X−I=.25 then −.25 at residual budgets 0 and 1 for p=.5. This uses classical convex order. [Area checks](tests/area.py) and [priority assessment](papers/PREFIX.md).

## 6. Multiple routes and signed conflicts

For the order restricted to the first j original positions let Cⱼ be total surviving cost and fⱼ the Boolean support there. Assume f₀=0. With a whole prefix the delivered indicator equals

    Σⱼ (fⱼ−fⱼ₋₁) 1{Cⱼ ≤ B}.

For every mask the budget indicators form an initial segment. The sum telescopes even through a negative transition. At a full-range horizon H the area equals (H+1) E[fₙ] − Σⱼ E[Cⱼ(fⱼ−fⱼ₋₁)]. In particular one cannot use the last position of a favorite route if a later contradiction can cancel an earlier success. Only positions completing documented positive or negative groups need processing.

[boolean.py](src/boolean.py) builds ordered decision diagrams for f before and after each change. Start with mass +1 at one root and −1 at the previous root, merge identical residual nodes, send mass (1−p) down a low edge, shift by the block's prefix cost and send p down a high edge. Even skipped variables can consume cost. Sum the terminal-true coefficients through B. The recurrence integrates all Bernoulli outcomes exactly up to floating-point error. Each transition uses O(B) time per reachable node per variable layer. Diagram width can grow exponentially. Full-support reliability provides a separate cross-check. [Small exact tests](tests/boolean_test.py). The oracle is evaluation-only.

## 7. Limits and intellectual debt

A corpus-adaptive BM25 score changes after deletion. So can an embedding computed from merged records, the evidence itself, and the writer's priorities. The derivation isolates fixed keys. It does not infer future demand or justify a particular text rewrite. [Correlated sampling](https://www.cse.ust.hk/~yike/sigmod17.pdf#page=3), [possible-world ranking](https://people.iiis.tsinghua.edu.cn/~jianli/paper/vldbj-ranking-final.pdf#page=10), [probabilistic lineage](papers/PREFIX.md) and ordinary tail sums supply the ingredients. The narrow claim tested here is whether separating the three effects explains measured reversals across memory tasks.
