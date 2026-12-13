# Decisions under uncertainty

## 1 · Information structure

An observation supplies two people, a provisional orientation, a confidence proxy, another predictor's agreement, a channel and an independent random association of the names to local labels. Type, month and modality are provided for the decision test. Let Y be the correct orientation, H the provisional estimate, K the label association and X the visible signals. None includes a future query or the outcome of a later message. A later packet names the record by its retained array position and either gives a person explicitly or refers to the local label. Only one packet per record is possible. The writer may discard, defer, revise or retain both forms. The scorer alone uses Y.

The central estimand is the conditional change in terminal correctness if a policy retains a key, holding the incoming flow and the reader fixed. Write R for a usable reference-dependent notice and H′ for the direction after interpreting it. With a common policy for named messages the incremental effect is

    G(x) = P(R | x) × [ P(H′ = Y | R,x) − P(H = Y | R,x) ].

Proof. Take the difference of the two success indicators for the same world. Outside R the two actions agree. On R the difference is +1 for a rescue, −1 for a damaging edit and zero otherwise. Condition on X and then R. No conditional independence is needed. Replacing the second probability by unconditional initial accuracy requires that arrivals be nonselective given X. This assumption can fail when a second reader must first emit a valid pair.

At initial accuracy .62 and late accuracy .96, receipt probabilities .90 and .15 give expected gains .306 and .051. The [chain observations](results/cells.csv) in those cells were .3173 and .0339. The effect is zero for a self-contained update even at high uncertainty. Without a cost or a commitment obligation, a policy retaining the original source can simulate immediate commitment and ignore future messages. Any harm from this option in the overwrite experiments is caused by the acceptance rule.

## 2 · Exact stopping

After deciding an initial orientation let p be its conditional accuracy. Let mⱼ be the probability mass of first arrival at time j, Sⱼ the probability of no earlier arrival, and q late accuracy. Waiting costs λ in units of terminal utility for each active interval. With no observations other than arrival and a fixed policy accepting the packet, a deterministic policy acts like a deadline d along the only history with no arrival. Randomization gives a mixture of such deadlines.

    V(d) = Σ over j ≤ d of [ mⱼ (q − p) − λ Sⱼ ].
    Sⱼ = 1 − Σ over k < j of mₖ.
    Wⱼ = max(0, mⱼ(q − p) − λ Sⱼ + Wⱼ₊₁),   W₅ = 0.

The recursion uses unconditional mass, so the maximum already includes the survival term. Alternatively divide by positive Sⱼ for conditional values. Stop immediately if the best expected gain is nonpositive. The [implementation](stopping.py) compares all five deadlines, backward induction and each of 16 time-indexed binary plans. Every call checks equality. For p = .62, q = .96 and λ = .02, a .90 chance of a packet at the specified delay distribution makes four rounds optimal with gain .2485. At .15, immediate closure is optimal. A synthetic front-loaded arrival vector (.60,.01,0,0) yields a one-round optimum. [Numerical solutions](results/exact.csv).

This objective prices one logical pending item per round. Variable-length metadata, compressed bytes and execution costs were measured separately. The recursion is not the optimum of a batch compression objective with shared codes. Packed-all keys remain allocated after first use even when logical value has expired. The simulation distinguishes physical and logical usage.

## 3 · Reconciliation versus keeping a key

Two provisional estimates have independent symmetric errors given a fair binary truth, with accuracies p and b = .75. On agreement the posterior that the first is correct is p b / [p b + (1−p)(1−b)]. On disagreement replace b by 1−b. If the posterior is below .5, invert the first estimate. At p = .62 and disagreement the posterior is about .352. This rule can improve the early estimate without any later evidence. The fitted version estimates the same probabilities from development outcomes. As the status of a binary disagreement reveals the alternative value, this does not extend automatically to many classes.

A later signal with independent symmetric error and accuracy q should win a disagreement only if its reliability exceeds that of the current choice, conditional on the available evidence. This follows by comparing likelihood ratios. With two votes, binary log-odds pooling also selects the larger absolute log-odds unless tied. The [12-dyad check](results/repeated.csv) cannot distinguish these rules. Such pooling is a heuristic for correlated NLP models. The known-bad-channel row is an oracle sensitivity study.

## 4 · Necessary and sufficient state

Suppose only the compact directed fact survives. Two worlds can have identical retained facts and opposite assignments K. The same notice “badge A” then requires opposite decisions. A decoder without K cannot recover both intended referents. Under equal conditional probabilities and no other clues, it cannot identify the referent above chance. This is a referent bound. A good provisional estimate can still predict Y above chance. One bit for K is sufficient when there are two possible names, one known address, and a fixed known message grammar. For a named notice, zero such bits are needed. For arbitrary permutations of k identities that might be queried separately, all k! maps can be distinguished and a fixed-length exact representation may require ceil(log₂(k!)) bits beyond the known identities.

The real question is which parts of a source can affect later decisions. At a fixed horizon, call two source states equivalent if every allowed future continuation requires the same outputs under the chosen decision rule. A lossless deterministic state representation must distinguish different classes, since otherwise an allowed continuation produces a contradiction. Storing the class suffices when its transitions are well defined. This is the familiar distinguishability argument from automata and sufficient statistics. If future operations include verbatim quotation, the small map fails.

## 5 · The price of selecting records

There are n indexed rows, m permitted to use a later label. For exact behavior, a future reader must distinguish inactive from both possible map values. Distinct selections or values are distinguishable by a request to a differing row that asks for its permission and mapped name. With all patterns possible and no retained side information, there are choose(n,m) × 2ᵐ patterns. Therefore a worst-case fixed-length code given n and m needs

    ceil(log₂ choose(n,m)) + m bits.

The [implementation](coding.py) uses a combinatorial rank, in-order values and a separate count header of ceil(log₂(n+1)) bits, followed by byte rounding. It exhaustively round-tripped all 9,840 ternary strings of lengths one through eight. The comparison keeps n values with all positions active and no permission mask. It implements a different acceptance rule. This distinction is essential.

With m/n approaching p, Stirling's approximation gives H₂(p) + p bits per slot for the selective code. Its first intersection with one bit occurs at p ≈ .227092. The curve stays above one for this p through every p below one. For k bits per active mapping compare H₂(p) + kp to k. When another stored field identifies activation at no added cost, the mask term disappears. If accuracy can be approximate, the selection is correlated with retained fields, the number of candidate policies is small, or a recipient need not know authorization, this bound may be irrelevant. At p = 0 or 1 a protocol-wide known rule does not need an explicit count header.

The math is standard [succinct set representation](https://www.imsc.res.in/~vraman/pub/soda02) and [enumerative coding](https://ndlsearch.ndl.go.jp/en/books/R100000136-I1574231875372033792). The relevance here is the measured cost of retaining the selection decision itself. The code is a size diagnostic. Ranking a 1,536-slot selection using Python big integers was much slower than bit packing, as [the recorded timings](results/observed_codec.csv) show.

## 6 · Path-level credit

A known undirected chain has only one continuation at each step, which invalidated the initial test. In the replacement generator, each decision presents two same-role incident records and exactly one true outgoing edge. Independent orientation bits give eight equiprobable three-hop paths conditional on an undirected skeleton. An orientation-blind, single-output method has expected success 1/8. The measured blind result was 31/256. With independent per-edge accuracy p and a strict unique-outgoing executor, success requires all six local orientation decisions to be right, giving p⁶. At .76 this predicts 19.27%, compared with 21.09% observed. Choosing a direction on conflicts by a tie rule independent of truth gives single-step success p² + p(1−p) = p and path success p³. Those predictions rely on the designed independence. Correlated errors and arbitrary graphs require direct measurement.
