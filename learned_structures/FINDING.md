# Learning to bind relationship words

**Keep literal relation keys when both sides use the same vocabulary. Keep the source when the language can change.** The strongest learned system here locates relationship words, writes a small directed record and follows an ordered list of keys. It solved 330 of 336 paths on unfamiliar graph structures with familiar wording, including both directions of all 80 mirrored pairs. With new sentence patterns and status expressions it solved **3 of 336**. I would keep it as an experimental control and would not train a larger version on this synthetic distribution.

## What the high score means

| Controlled change on the same eight histories | All required facts stored | Correct path |
|---|---:|---:|
| Familiar relationship words | 98.21% | 98.21% |
| New shared words, coach and teammate | 98.21% | 98.21% |
| Shared invented words, zuron and velki | 98.21% | 98.21% |
| Same stored histories, unrelated names in questions | 98.21% | 4.17% |
| Invented words, add the prefix “Foz.” | 96.13% | 47.62% |
| New syntax and polarity phrasing | 2.68% | 0.89% |

The two most damaging failures require different interventions. With inconsistent keys the reports were preserved. An arbitrary alias dictionary cannot be inferred from the supplied text. With reworded reports the writer itself frequently reversed or misplaced participants, and many facts never entered memory. A better ranker would have little to work with there. The [interactive explorer](EXPLORER.html) lets you separate these failures at each stage.

**The fair comparison is much closer than the headline comparison.** On new shared words, projecting to fixed relation classes scored 11.90%, using exactly the same neural weights as copying. Keeping the literal string restored distinguishing information. A nonparametric template scored 91.07%. A fallback using the same neural endpoints and copying unknown words scored 94.64%. All of the copy model's remaining 12 net successes over that fallback came from questions combining familiar kin terms with unseen keys. The fallback drops known terms whenever unknowns occur. Both systems solved all mirrored pairs. The test demonstrates the value of retaining identity, with little evidence that a neural model is essential for that capability. The rules knew the familiar grammar and were perfect there.

**The estimator can mistake punctuation for structure.** In the primary fit the extra period became a spurious relation in all 168 April questions, and in none of the January questions. A separate input intervention reproduced the logit flip. Moving the date outside the tagger's local window removed its influence but could leave both predictions wrong. Two of four fits showed this error. This is a reproducible counterexample to equating a temporal score drop with loss of old facts.

## What survived external validation

No neural system tested here established reliable transfer. On 288 independently authored Wikipedia sentences with two marked relatives, the primary model chose the right child → parent direction on **100**, versus **225** for the frozen lexical cue. Even correcting all 95 malformed outputs would leave 93 reversals. This is a deliberately easier component test. [The transfer report](research/NATURAL.md) covers sampling, uncertainty, model-blind review and limitations. The experiment did not test unconstrained personal dialogue.

On familiar synthetic reports the learned writer used 759.25 serialized tokens and 435.125 compressed bytes per history, compared with 2,043.75 tokens and 1,169 bytes for exact raw storage. Its unique fact recall was 97.50% and precision 97.20%. This measurement excludes the shared model from the per-user charge. There are 10,911 parameters and a 59-token vocabulary shared across histories. The artificial inputs repeat many phrases and mark all entities. The saving says little about semantic compression of actual conversations.

## Research decision

1. **For a controlled schema**, store the original key alongside the directed participants, observation time and status. Use explicit order and validate which names a question can actually ground. A hand parser is attractive when the grammar is known. Never treat copies of different strings as verified synonyms.
2. **For open conversation**, retain a reversible source record while evaluating any proposed structured index. An uncertain extraction can be wrong in a way no future retriever can repair. A fallback to source is a design recommendation, untested in this study.
3. **Before more training**, reserve fresh naturally authored examples, hide answer labels, and cross actor direction with surface order, paraphrase, alias evidence and irrelevant punctuation. Compare a cue, a template that keeps known and unknown keys together, a pretrained relation extractor and a constrained pointer at equal marked-mention access. Measure valid wrong-way links independently of invalid outputs. Require a positive paired lower bound against the strongest simple baseline in both orientations before scaling. FewRel here is now exposed. No such later test has been run.

This supports a **negative result and a diagnostic protocol**. Copying, variable binding, program execution and order-sensitive tests have substantial precedent. The new evidence is the separation of alias failure, true storage failure and an apparent temporal failure under matched interventions. The small family count, given mentions, deterministic executor, short chronology, rule-sensitive baselines and failed natural transfer preclude an ICML-level algorithm claim. See the [derivations](MATH.md), [prior work](research/COPY-RELATED.md), [complete results](RESULTS.md) and [audit](research/TRACE.md).
