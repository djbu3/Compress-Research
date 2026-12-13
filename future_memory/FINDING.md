# A memory can preserve the facts and still lose the reference

**Study 9 · Decision for the next experiment**

Keep complete versions of an event together when future corrections may refer to old combinations of details. Preserve their order when timing or reversal matters. Use a losslessly compressed source as the natural-language baseline. Test a compact event view alongside it only if measured savings in reading justify the extra copy. Do not replace the source with a learned writer on this evidence. We found no dependable natural-language compression winner.

## What changed since Study 8

Study 8 supplied the record address. Here, messages like “the one that used to be at Ash at eight when it was on hold” require first finding the plan. Retaining every separate attribute can make a false combination look real. In one measured history, Jo had Ash at 1pm held, Oak at 8am held, and Ash at 8am open. Every pair in “Ash, 8am, held” was genuine for Jo. The full triple applied only to Sam. A pairwise representation blocked two legitimate corrections. [Inspect the trace](results/typed/pair_failure.json).

**Three sources of failure must be measured separately.**

1. **Lost binding.** In the high-change simulation all methods answered current-state probes perfectly. Independent field sets handled only 6 of 224 requests requiring a change. Complete per-plan versions handled 224. Ordered versions required 337 compressed bytes versus 275 for separate fields. Typed input made extraction perfect by design.
2. **Genuine ambiguity.** Even full history cannot resolve a reference that points to several plans. A smaller state that keeps only what to do could reject perfectly. It beat stronger encodings on bytes in 202/384 synthetic conditions. In every one, fewer than 23% of sampled old descriptions still identified one plan. Additional truthful detail was valuable. On the separate synthetic transfer grid, a random third attribute raised the unique share from 25.15% to 55.31%. These percentages depend on the tested streams and codecs.
3. **Reader failure.** Two independent AI reviewers agreed that 111 of 144 sampled text memories supported the required value. On that subset the fixed Qwen reader produced 47 accepted values. Three unrelated demonstrations raised this to 66 without changing a single stored byte. The support sample spans 12 source dialogues. The prompt intervention was exploratory and the judges were AI agents. On the actual original user turns alone, the locked raw score rose from 8/23 to 15/23. Some gain came from easier formatting, and value-based grading also improved.

The last result argues for an evidence audit before training writers on apparent failures. A supervisor that treats every failed answer as a lost fact will teach the writer to repair material the reader already had. The converse also occurred. A right value sometimes came from an incorrectly bound memory.

## A restricted mathematical insight

A row can have zero marginal value for every permitted present **and future answer**, yet be useful for lowering the cost of subsequently encoding other rows. Keeping it can even reduce next-step storage and increase final storage under repeated local minimization. The [two-field example](MATH.md) proves possibility. The [one-row experiment](analysis/witness/option/README.md) shows how rarely the tested reserve paid for itself. The broader irreversible-subset gap adapts earlier [streaming set-cover arguments](lit/GAP.md). Richer lossless codes largely removed the practical benefit of optimizing small witness subsets.

## Publication decision

**No case yet for an ICML algorithm paper or a large training run.** Sufficient state, temporal joins, update-aware audits, bounded counting and the streaming geometry have close predecessors. The defensible result is a controlled diagnosis of how an apparently compact, exact correction system can cease doing useful work, alongside the reader control and the cost reversal. No estimate here measures how often people actually make such references in lifelong open-domain use. The human-authored clips are short, selected for revisions, and the paired swaps are constructed. The Markov calculation assumes the generating law. One model and AI-only reviews leave substantial evaluator uncertainty.

The next test should collect longer dialogues where an initial reference is genuinely underdetermined and a later clarification is independently provided. Freeze a reader and compare complete versions, a lossless transcript and an event view at matched total costs. Ask whether the estimated probability of a unique referent predicts the value of clarification compared with retrieving more text. Count unnecessary questions, incorrect actions, missed valid changes and user burden. Reconsider training only if the benefit holds on unseen users with independently checked evidence.

[Measurements](RESULTS.md) · [Mathematics](MATH.md) · [Text audit](analysis/LANGUAGE.md) · [Closest work](lit/REVIEW.md) · [Reproduce](REPRODUCE.md)
