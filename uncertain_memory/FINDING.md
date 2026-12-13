# What must survive a correction?

**Keep the information needed to interpret a future correction. Decide whether to trust that correction separately.** On our controlled task this meant keeping a temporary link from two local labels to two names. A fixed representation of that link matched keeping the whole source for direction updates and beat the learned selective rule. It could not reproduce the rest of the source. I would keep recoverable source text for open conversations until we can identify which later questions and corrections the compact representation supports.

## A concrete example

An early report says that Nora and Owen are related. Nora wears badge B and Owen badge A. The provisional writer assigns the child role to Owen. A later note says “The child was B.” Saving the predicted relationship alone loses the association needed to use the note. With two known people, one extra bit records which person wears A. Saving enough to resolve a correction does not guarantee that the correction is accurate.

This example describes an engineered information channel. We gave each update a stable record address and randomized the local labels. The simulation explicitly controls how often the second message arrives and whether it is reliable. A version with the person's name directly in the update serves as a control.

## Result on genuinely ambiguous graph routes

128 unseen binary-tree histories, 28 edges per history and two three-hop requests. Each decision point has two possible continuations after erasing direction. The same histories and early guesses are used in every row.

| Policy with reliable late notices | Correct bindings | All required edges present | Exact directed path | Mean bytes while waiting |
|---|---:|---:|---:|---:|
| Commit immediately | 75.98% | 44.53% | 21.09% | 874.88 |
| Learn which mappings to keep | 85.21% | 62.11% | 41.02% | 888.92 |
| Keep all mappings, packed | 86.52% | 62.89% | 44.14% | 882.88 |
| Retain full incoming frames | 86.52% | 62.89% | 44.14% | 8,263.54 |

The packed policy gained **23.05 percentage points in exact path retrieval** over immediate commitment, paired 95% interval 17.19 to 28.91. A second reader using the known two-child constraint raised both absolute scores to 46.09% and 67.97%. Making notices self-contained removed the mapping benefit completely. Reducing late correctness from 96% to 55% changed the packed policy's exact path score to **6.64%**, below the unchanged immediate baseline. Retaining the option is cheap here. Using every option can cause harm.

We rejected the first chain-only retrieval test after an independent reader found a 100% direction-free shortcut. The table above comes from the subsequent locked fork test. The [audit](analysis/SYNTH_AUDIT.md) explains why better per-edge prediction also need not mean better complete paths.

## What the pretrained models solved

A frozen NLI encoder given a known parent–child relationship identified the child in 63 of 72 fresh Wikipedia sentences and 44 of a separate 48. This is a constrained direction test. On the second 48 the simple cue got 39 and the revised structured Qwen writer got 30. Requiring a correctly asserted typed fact reduced the revised writer to 28, versus four with its original format. The format revision changed several instructions and examples after the first panel. A stronger direction classifier alone does not establish a faithful general writer.

The earlier event writer retained a direct relationship with the same direction on 41 of the 58 articles that an independent reader considered explicit. One direction reversed, one became indirect and 15 were unresolved. The natural tests used AI readers blinded to reference labels and model results, with no human adjudication. Two reference directions conflicted with direct readings. [Audit and examples](analysis/LANGUAGE_AUDIT.md).

## Does waiting transfer?

* **Controlled follow-ups on actual sentences.** In the paired mixture of intact and redacted inputs, structured Qwen direction accuracy rose from 61.81% to 69.10% with the mapping, a 7.29 point gain [3.99, 10.76]. The simulation-trained selection rule reached 66.49%. This channel was imposed experimentally. On intact text, all successful changes filled invalid pairs. No reversed pair was corrected. A stronger NLI starting point on intact text declined from 87.50% to 85.76%, with an interval including zero.
* **Separate naturally authored statements about the same people.** Only 12 disjoint repeated pairs were available. Across both delivery orders, first-only orientation was 95.83% and keeping the more confident direction reached 100%. The difference came from one pair, with interval 0 to 12.5 points. All methods tied on pairs with directly reviewed evidence. These are ordered replays of encyclopedia sentences. Real lifelong dialogue remains untested.

## Why a selective policy can cost more

If a future update has to distinguish a discarded mapping from either of two retained possibilities, the system may have to store which rows are active. In 1,536 simulated rows, the learned rule selected 491. An exact combinatorial code for their positions and values used **236 bytes**, versus **192 bytes** to keep all mappings. When a selector is already recoverable for free, the selected values alone would use only 62 bytes. The [derivation](MATH.md) gives the assumptions under which the crossover is about 22.71%. This is a conditional counting fact, not a universal law for compressing text.

## Research decision

The strongest result is an evaluation finding and a warning for memory design. Model confidence estimates present correctness poorly in some settings. Even perfect confidence would not tell us whether future evidence will arrive, need an old reference, or be trustworthy. The evidence gives no reliable practical advantage to fitting a new deferral policy. The zero-price learned stopping rule tied the simpler strategy of reconciling the initial estimates and retaining all keys.

The next useful experiment is a source-preserving shadow test on independently reviewed **real conversational corrections**, with unseen reference forms, unmarked participants, multiple conflicting updates and changing receipt reliability. Give both policies access to named corrections, measure the cost of locating the target record, and require improvement over a strong sentence-level entailment reader plus a compact reversible record. Until then, keep compact mappings only where a known protocol makes them sufficient. There is no basis here for a broad deployment switch, scaling a neural writer, or an ICML algorithm claim. [Closest work](lit/LITERATURE.md) already includes learned deferral, probabilistic alternatives and read-time conflict resolution.
