# What has to survive?

## 1. Sufficiency depends on the interface

Let H be a finite sequence of observations, M its serialized memory and U a causal update function. A receiver gets only M and an operation o. An operation may request evidence, apply an observation, refuse an ambiguous change, or ask for clarification. Let the full-history specification return a response and transition to the next history. Include evidence provenance in the response whenever it matters. A code is exact for a family F when every legal future operation string from F produces the same response trace on the code and on full history. Treat invalid operations as explicit errors so the legal domain itself cannot become a side channel.

**Deterministic case.** Define H ≡ G if all future traces coincide. Equal codes imply equivalence since a deterministic receiver given the same inputs has only one trace. Conversely use the equivalence class as state. A common first operation gives the same output, and all suffix tests agree by definition, so the successor class is well defined. Induct. With C finite classes, a fixed-length code needs at least ⌈log₂ C⌉ bits. An ideal class index attains this bound with a shared transition table. That table can be enormous. Causal computability, latency, context size and the price of a learned decoder remain separate questions. This argument is classical state minimization. See the [prior work](lit/REVIEW.md).

If two equiprobable histories collapse yet their required outputs differ for one common operation, any reader has average exact success at most 1/2 on that pair in the absence of other signals. The converse fails. A weak reader can fail on two fully distinguishable texts. That distinction drove the independent storage audit.

For stochastic futures specify a joint law on history and exogenous inputs, or an environment kernel conditioned on responses. Sufficient predictive state preserves the conditional law of relevant future outputs given available inputs. Preserving only the optimal action can be cheaper. A distributional formulation minimizes I(H;M) subject to expected distortion at most D, with a fixed decoder class and demand law. A causal stream adds the update constraint Mₜ₊₁ = U(Mₜ,Xₜ₊₁) and should charge expected serialized length, computation, delay and rewrites. Mutual information is an idealized information cost. Token counts and actual packets are measured separately. An information bottleneck trained only against today's answer can discard all details differentiating histories on tomorrow's update. If actions change later observations, forcing a common suffix estimates only a controlled contrast. It does not identify interactive policy value.

## 2. Co-occurrence can be necessary even when every fact survives

Each plan i has an ordered history of tuples Hᵢ and a latest tuple. A cue c assigns values to some fields. Let S(c) be the plans with **one historical version** satisfying every assignment. This is a same-version existential join. A successful singleton edit appends the revised current tuple to the identified plan. Every other request is rejected. There is no assumption that the speaker supplies i.

For returning S(c) on widths up to k, store the latest tuples and each plan's distinct k-column projections. To answer a shorter cue, extend its field set to k and project the stored relation back down. Necessity follows by querying a tuple in the symmetric difference. Equal projection sets remain equal under a shared append because projections accumulate by union. Equal matches and equal current tuples make the same edit append the same row to the same plan. Induction covers repeated edits. The claims require immutable plan identities, append-only historical membership and fixed fields. No statement about which version was first or who said it follows from these sets.

**Strict width hierarchy.** On k+1 binary fields separate even from odd parity rows. Add the same current tuple made of a third symbol. Every k-column projection agrees, because the omitted bit can enforce either parity. A complete binary row occurs in just one history. Assign the two histories to two different plans, then swap them. Every narrower index and every current answer agrees across worlds. A full cue identifies opposite plans. For k=1 this is simply swapping which time went with which venue. Reversing old rows instead leaves all existential signatures unchanged and can change an ordinal answer. These are examples of classical lossy joins and order loss.

The [witness study](analysis/witness/README.md) solves a different problem. Restrict states to observed rows including the current row. Cover each required projection by a retained witness with minimum total byte cost. The finite recurrence and brute-force tests establish the restricted optimum. Keeping the smallest feasible subset each time may sacrifice later compression opportunities even while preserving **all** specified answers. The [competitive analysis](lit/GAP.md) adapts a streaming set-cover construction. For binary unary evidence and mandatory latest row, the worst-case competitive order in number of retained rows is Θ(√d) for d fields under irreversible subset retention. Arbitrary codes escape this bound. A code for unary answers can store only per-field value sets and the current tuple.

## 3. What can safely disappear for edits alone?

Suppose the receiver need only identify the unique plan or emit a generic rejection. A per-cue register has N+2 possible labels for N≥2 plans.

- **Empty** if no plan has ever matched.
- **i** if only plan i has matched, including repeated matches.
- **Shared** once at least two plans match.

To observe a new version, visit its keys. Empty becomes the owner, the same sole owner stays, a different owner makes the key shared, and shared stays shared. This is the image of set union under a commutative idempotent operation. Current tuples plus these labels suffice for arbitrary sequences of such actions. Shorter references can combine labels from wider keys by the same operation. Shared owners are irrecoverable but irrelevant to this particular decision.

**Per-key minimality.** Two different sole owners, or a sole owner versus anything else, are distinguished immediately. Empty and shared both reject now. Permit an external observation assigning that cue to one known plan. Empty can now accept while shared still rejects. Hence the labels are pairwise distinguishable in this local automaton. This needs an available operation adding the cue. It does not imply that a full collection of registers has (N+2) raised to the number of keys independent states. Attributes co-vary. A complete tuple code can use fewer bytes.

**Limits.** If an owner can retract the only matching version, the shared sets {A,B} and {A,C} demand different results after A retracts. Asking “which two?”, introducing an unindexed conjunction, revising an alias or limiting the time window can also invalidate this compression. A refusal is often the safest behavior. A system that always refuses fails to resolve even one useful correction.

## 4. Predicting when an old description still identifies its owner

For a controlled calculation take N independent plans, each with m historical versions, four fields from fixed alphabets of size D and a k-field cue drawn from a uniformly sampled historical version. Every other plan must avoid that cue in every version. Versions on the original plan do not count against uniqueness.

Under independent uniform draws,

    P(unique) = (1 − D⁻ᵏ) ^ ((N−1)m).

Thus the number of versions per plan compatible with a desired probability u is at most log(u) / ((N−1) log(1−D⁻ᵏ)). This depends on the collision probability and the history length. A larger byte budget cannot distinguish two genuinely valid referents under the stated evidence.

For the local process each step picks one of four fields uniformly and redraws it uniformly, possibly unchanged. Fix a rival and let r count differences from the target on the k requested coordinates. At the first version pᵣ = binom(k,r)(D−1)ʳ / Dᵏ. Kill the process on reaching zero. On positive states r=1,…,k the substochastic matrix T moves down with probability r/(4D), up with (k−r)(D−1)/(4D) and otherwise stays. Probability lost from r=1 corresponds to a hit. Stationary uniform initialization, symmetry and independent rival processes give

    P(unique) = (p T^(m−1) 1) ^ (N−1).

This prediction has no fitted parameter. The calculation is a hitting probability in a finite Markov chain. The [transfer test](results/transfer/means.csv) varies D after deriving the mechanism. It tests a known transition law on new alphabets and random seeds. Actual dialogue violates uniformity, independence and the assumption that the intended historical cue is known. A future study would need a causal estimate of the avoidance law on observed conversation.

For any one true cue, appending a truthful attribute from the same version gives a subset of S(c) still containing the original plan. Hence unique resolution can only improve. The **additional** benefit of choosing the best attribute measures an upper bound on the value of knowing which clarification works. Comparing random and best truthful cues assumes an oracle speaker. Neither estimates willingness, cost or misunderstanding in a real clarification exchange.

## 5. Answer value versus storage value

Use a value function Vₜ(M) = min over legal actions a of {current byte-time and error cost + expected Vₜ₊₁(U(M,a,X))}. Whether retaining one more row helps depends on the joint future law and the state transition rule. With free disposal and optimal future policy, adding a row for free cannot harm because it can be ignored. If each step forcibly re-minimizes, a new local optimum can destroy that dominance. For binary rows 00, 01, 10 with the last mandatory, 00 is redundant for all unary queries. When 11 arrives it permits a two-row cover {00,11}, versus three rows without it. If 10 arrives again, the branch that kept that smaller cover now needs three rows while the other needs two. The [intervention](analysis/witness/option/README.md) verifies this reversal by enumeration. Include temporary carrying cost before recommending any such reserve.
