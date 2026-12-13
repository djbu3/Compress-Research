# A certificate for discarding two-action proposals

This is an upper bound for *scanning a specified two-action neighborhood*. Its correctness is mathematical. Its computational value depends on feature availability and evaluation cost. It does not make a two-step greedy policy globally optimal.

## Setting

Fix a resident set S, two distinct candidate records i,j, and a query q. Each selected record has immutable identity and content. Let L_q(X) be the set delivered by the retriever on X. It must satisfy contraction consistency

\[
 X\subseteq Y \implies L_q(Y)\cap X\subseteq L_q(X).
\]

For our retrieval operator, every record has a fixed query score and fixed tie position. Sort the records present in X by that common order. Take the longest complete prefix with additive, nonnegative costs totaling at most B. Deleting a record cannot increase the cumulative cost preceding any surviving record, proving consistency. A fixed top-k with a stable total order is the special case of unit prices. Empty delivery is allowed. A record longer than B blocks its entire suffix. The proof remains valid when both members have equal scores, provided the tie order does not depend on the active subset.

Define \(R_{ij}=L_q(S\cup\{i,j\})\), \(R_i=L_q(S\cup\{i\})\), and similarly \(R_j\). Contraction gives

\[
 R_{ij}\setminus\{j\}\subseteq R_i,\qquad
 R_{ij}\setminus\{i\}\subseteq R_j.
\]

Let \(v_q(R)\in[0,1]\) be the actual utility of delivered text. Let \(f_q\) be a monotone upper envelope on delivered sets, so \(v_q\le f_q\). In the static synthetic experiment, \(f_q=v_q\) is the probability of completing the demand given all retrieved facts. It is a convex combination of an all-facts indicator and the fraction of required facts delivered. In the offline evidence check, \(v_q\) requires a complete uncontested route. We obtain \(f_q\) by ignoring conflict groups but keeping all required positive groups. These functions are monotone in the **delivered** support, although \(v_q(L_q(X))\) can decrease when X grows.

## Upper bound

Set \(m_q=\max\{f_q(R_i),f_q(R_j)\}\). Let E be a conservative event containing every case where both candidates are delivered and removing either one from the delivered set could strictly decrease its positive utility. Then

\[
 v_q(R_{ij})\le m_q+(1-m_q)\,\mathbf{1}_E.
\]

**Proof.** If \(v_q(R_{ij})>m_q\), then \(f_q(R_{ij})\) exceeds both singleton envelopes. Monotonicity and the two inclusions imply \(f_q(R_{ij}\setminus\{j\})\le f_q(R_i)<f_q(R_{ij})\) and analogously for i. Thus both members are delivered and both are indispensable to this strict increment. The event E must hold. On E, one is a universal upper bound. This reasoning uses neither submodularity nor greedy optimality. It applies even when adding an item to S has negative realized gain.

Safe tests used here include these three successively tighter events.

1. **Cost.** Both can fit, i.e. \(c_i+c_j\le B\). For a full store this condition is always true.
2. **Positive contributions.** In the synthetic union-of-facts model require each candidate to contain some requested fact absent from the other. If every relevant fact of i is also in j then dropping i loses no relevant fact. This condition is necessary even if a selected resident also carries the apparently exclusive fact. Such a resident can make the bound loose. In general the resident could be pushed out of the delivered prefix. Do not subtract the entire resident store's support. With real witness conjunctions require each new position to occur in at least one positive group that is feasible within the 64-position universe. Two positions can be required jointly for one atom, so subtracting shared atom labels would be unsafe.
3. **Prefix feasibility.** Let h be the worse-ranked of i,j. Let D be the sum of delivery costs of S members preceding h. Both candidates appear if and only if \(D+c_i+c_j\le B\). This assumes no skipping. It holds with nonnegative costs, any fixed tie break, strict-prefix packing and a fixed total order.

For multiple eligible alternative routes, any possible decrease of support must involve at least one affected positive group. Taking the union across routes safely overstates that possibility. We set every bound to zero on a natural-layout query if even the full 64-position universe contains no possible positive route. This common acceleration uses the offline evidence oracle.

**Conflict counterexample.** Suppose a toxic record T contradicts a proposition, while candidate y supports it and x is irrelevant. Rank x, y, T at k = 2, with S = {T}. With x alone, there is no positive support. With y alone, the contradiction defeats its support. With both, T is displaced and the proposition is uncontested. Requiring both to carry positive support and using *actual* singleton utility would falsely upper bound the pair by zero. The corrected envelope gives one at y alone. The fallback instead makes all conflict-exposed queries inconclusive at one. The diagnostic explicitly tests this counterexample.

**Possible strengthening, untested.** If every record v supplies an exact atom bitset \(F_v\) and \(U_i=\bigcup_{v\in R_i}F_v\), the delivered pair's support is contained in \((U_i\cup F_j)\cap(U_j\cup F_i)\). This follows from the same two subset inclusions. Its monotone utility can replace the exceptional constant one. General multi-record witnesses require record-level sets or a separate closure calculation.

## Screening condition

Let \(w_q\ge0\) be normalized estimated probabilities, \(z=\sum_q w_q v_q(L_q(S))\) and \(U_{ij}=\sum_q w_q[m_q+(1-m_q)\mathbf 1_E]\). With positive additive *selection* prices p, the true density of a feasible pair is at most

\[
 (U_{ij}-z)/(p_i+p_j).
\]

If this bound is strictly below the current best single-action gain per cost or the stop option zero, the pair cannot win. We retain near ties with tolerance \(10^{-12}\). An insertion using nonadditive storage can instead divide by its exact positive incremental price. The delivery-prefix calculation still requires contraction.

**Special case.** From an empty state, if no pair can co-occur in a prefix, pair utility is at most the sum of the two nonnegative singleton utilities. Dividing by combined positive price cannot give a ratio strictly above the better singleton. At a nonempty state, the same statement requires additional assumptions because two actions can share displacement losses. Even in a purely monotone storage problem, a one-at-a-time greedy stop can miss two actions that are valuable only together. Two-action search can likewise miss a pure three-way conjunction.

## Failure boundaries

* Rebuilding BM25 collection statistics after insertion, rerouting a query based on the subset, query-dependent normalization of mixtures, subset-dependent tie scores, mutual diversification and learned rewriting can invalidate the fixed order. A different order can reveal a third record simply by inserting i and j.
* A packing rule that skips oversize records can violate consistency. With costs 3, 4, 2 and budget 5, a scan delivers the first and last. Delete the first and the middle takes the space previously available for the last.
* Shared headers, token-boundary interactions and re-encoding costs require a separate proof of contraction. Here each record's price is charged independently. The oracle diagnostic never treats those sums as a compressed store's actual token count.
* A support-only upper bound assumes the positive witness database is complete for the *evaluation rule*. Human omissions, alternative arguments, context-sensitive meaning, and role changes can invalidate a claim about true semantic utility. Any hard predicted label without certified one-sided errors can create false pruning.
* For synthetic streams, this certificate relies on a known demand vocabulary, explicit incidence and historical estimates. For real benchmark data, the oracle uses the inaccessible reference panel and actual query mix solely to test the inequality. It supplies no deployment decisions, no learned policy and no measured benchmark recall improvement.
* The envelope concerns a single search step in a fixed candidate pool. It cannot account for future generated columns, outcomes of reranking after a rewrite or the opportunity value of storage tomorrow. A lower pair evaluation count need not translate into less elapsed time.
