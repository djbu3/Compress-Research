# Language scores and delayed messages

**The revised prompt recovered the child more often on the fresh 48 sentences. The effect of delayed messages depends on which text and which reader produced them.** With the revised prompt on intact articles, every successful revision filled a missing or invalid pair. None fixed a reversed pair. The gap intervention behaved differently.

## What was checked

An AI reviewer independently checked the saved artifacts with the [standard-library audit](../tests/audit_language.py). Run `python3 -B tests/audit_language.py` from the Study 8 directory. The audit imports no study code, writes no outputs and makes no model calls. It passed against the corrected files.

| Saved evidence | Check |
|---|---|
| 1,080 generated responses | Rebuilt the chat prompts and digests from the saved templates, marked texts and prior prose. Parsed all 888 structured responses and checked the 72 blinded prose joins. |
| 264 control inputs | Recovered all 528 repaired hand and tiny outputs from the original swapped fields. Verified unchanged cue and NLI records. Decoded NLI endpoints, type, status, month and confidence from the probability triples. |
| 1,512 [language scores](../results/language_rows.csv) | Recomputed per-item flags, core rates in all 48 summaries and the point estimates of the paired differences. Verified 984 [direction scores](../results/orient_rows.csv), 15 summaries and 72 prose comparisons. |
| 456 badge replays | Independently reconstructed assignment, channel, delivery, delay, invalid-message suppression and each policy decision. All 32,832 item scores, the principal accuracy and change rates in 342 summaries, and the 456 named-control accuracies agree. Checked initial and final byte lengths and time-averaged byte and zlib lengths from the saved states. |

The initial language table omitted the confirmation review metadata. The corrected grading code joins both reviews and keeps the 58 and 40 directly supported subsets separate. The earlier full-panel direction results stand. These checks establish internal agreement with the stored outputs and reference keys. They do not independently verify model execution, source truth, timing, tokenizer counts or bootstrap limits.

## What changed under the prompt revision

On the 72 initial sentences, the revised prompt scored 49 correct directions versus 16 under the original. The revised prompt alone got 37 right, the original alone got four right. These data informed the revision. On the separate 48, the corresponding scores were **30 versus 7**, with 25 gains and two losses. Valid marked pairs actually fell from 36 to 35 on that panel. Reversed pairs fell from 29 to five. Both prompts received the target names. The revision changed instructions, examples and role names together, so the comparison cannot isolate a single cause. In [paired results](../results/language_paired.csv) the table subtracts the revised score from the original, so improvements appear as negative differences.

* **The target matters.** The generic NLI control got endpoints in the correct order on 64 of 72 initial sentences. It emitted a correct ordered parent relation on seven and also asserted positive status on just one. The known-kin comparison instead supplies the relation and forces a choice. Its 63 of 72 and 44 of 48 measure only direction. The replay also supplies the relation and scores only the ordered pair.
* **Reference and reader judgments differ.** On n62 and c02 the directly stated child was Nora while the release key indicated Owen. Original labels remain the primary reference. The [orientation table](../results/orient.csv) reports both choices on the same directly supported subsets. The prose reviewer read only blinded outputs before this audit. Of 58 directly supported originals, 41 retained the same explicit direction in prose, one reversed it, one became indirect and 15 were unresolved. Three other prose outputs made an indirect original explicit. The 44 release matches across all 72 therefore include three stronger assertions than the original reader found.
* **Unknown type needs care.** The parser uses unknown as a fallback on malformed rows. The abstention count can include formatting failures. Opaque examples have no complete acquisition score. A direction alone supplies no evidence of having learned an arbitrary label.

## Delayed-message decomposition

These are counts from four paired transport draws per sentence, with 288 opportunities for observation per row of this table. The same random draws are reused across methods and visibility settings. Each row has 157 attempted sends. A second reader must produce both marked endpoints for delivery. The remaining columns split gains and losses when every mapping is retained.

| Initial reader | View | Delivered | Invalid to correct | Reversed to correct | Correct to wrong | Net correct |
|---|---|---:|---:|---:|---:|---:|
| Revised prompt | Intact | 108 | 13 | 0 | 3 | +10 |
| Revised prompt | Gap | 119 | 2 | 34 | 4 | +32 |
| Original prompt | Intact | 121 | 7 | 22 | 5 | +24 |
| Original prompt | Gap | 106 | 4 | 9 | 32 | −19 |
| Known-kin NLI | Intact | 108 | 0 | 8 | 13 | −5 |
| Known-kin NLI | Gap | 157 | 0 | 57 | 9 | +48 |

Thus a second reader with lower standalone accuracy can improve an intact first pass through selective delivery. In the revised intact condition, accepting messages only for initially invalid pairs would have saved all three losses on these draws. This is a retrospective observation. Generalizing that rule would miss 34 successful reversals under gaps. In the gap condition a full article supplies the delayed reading. For intact articles the delayed reading comes from previously generated prose, and the NLI arm uses the revised prose extractor. Changing visibility also changes the source of later evidence.

The unit of uncertainty is the original sentence. The 72 sentences were reused across views and draws. No arrival was observed in natural chronology. An incoming notice identifies its row for free. A name resolves the binding directly, and all policies agree in the [named control](../results/named_control.csv). With a badge, retaining the assignment suffices for this single update. The external replay asks no path questions and does not test retrieval among the 72 identically named pairs.

The [external summaries](../results/external.csv) average serialized storage over states zero through three. Cost columns on the 58-item subset still describe the full 72-item batch. The timing columns cover state updates and omit reader inference. A forecast trained on signed gains has a different target from the binary event of rescue, since harmful revisions subtract from gain.
