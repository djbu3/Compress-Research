# Revision-capable memory and its controls

An assistant needs to keep the old facts, locate the right item, decide whether it is entitled to change it and make the new state available to the next request. Those are separate capabilities. A compressed packet can pass the first test and fail every later one.

## Stored representation

One state contains a sequence of speaker-tagged utterances and a sequence of change records. Each generated change carries one or more source turns, a predicted object name, an attribute, a value and a status. The position of the last supporting turn is the report time. A restaurant closing “tomorrow” is distinct from a speaker mentioning the closure today. We preserve strings like “tomorrow” verbatim when the writer supplies them. The datasets provide no reliable absolute reporting dates.

For each object, apply simultaneous reports at turn t as one patch. Replace the list for every reported field and carry the remaining fields. A snapshot is keyed by the predicted object and t. Multiple values can coexist within a field in the same patch. Carrying is a modeling assumption. A change of venue can invalidate its old address even when no one explicitly reports a new address. Reused object names merge histories, while inconsistent names split them. The initial prompts ask the writer to keep these identities distinct. There is no external graph or hidden historical ledger to repair them.

The main joint code interns repeated strings, stores report-time differences and keeps only patches and the full recoverable source. Every key, provenance link and dictionary is inside the serialized packet. No saved embeddings, retrieval results or matched evaluation paths are needed. [Byte-level alternatives](analysis/structural/README.md) decode to identical logical changes. There are three different things the codec can preserve exactly.

1. The source packet restores the speaker-prefixed human transcript, including transcription errors.
2. The change packet restores **accepted writer rows**. It cannot recover unsupported fields or rejected syntax.
3. Full snapshots restore the materialized states. They need not identify which unchanged values were explicitly reported again.

If an object's fields first reported at t=0 stay fixed for T steps, the snapshot text repeats their values T times. The change list needs one report plus the later changes. This advantage in a decoded representation need not survive general-purpose compression. A copy codec can exploit even the repetition that a dictionary or normalization scheme removes. The cost tables include both measurements.

## Query-conditioned graph

Rebuild overlapping pairs from each legitimate view. Run BM25 with k₁=1.5 and b=0.75 over the pairs and rerank up to 32 with the frozen MS MARCO MiniLM cross-encoder. Flatten in ranked order, deduplicate corresponding records and restore chronological order for display. Skip whole records that would exceed the 192-token cap. Include original turn markers in the price. The cap applies only to retrieved evidence.

The directed query graph connects the incoming request to ranked versions and each version to all original turns supporting it. The main score for source turn i is

    1 / (3 + rank_source(i))
      + 1{i is among last four} / (2 + n − i)
      + Σ over the six highest ranked versions citing i of 1 / (3 + rank_version).

Ranks and i are zero-based. The root passage and cited turns come from the same packet. A matched source control omits the sum. An event control uses event references instead. Edges are transient. A turn inherited by several versions can accumulate several votes. Long snapshots also produce more links. The [vote interventions](analysis/retrieval/README.md) hold the rankings fixed, replacing the sum by the contribution of the changed turn, dividing by degree, capping at the strongest vote, or scaling the entire combined mass. This isolates two sources of bias that a model trained on record frequency could inherit.

## Fifteen primary deployments

|Name in tables|Persistent state|What is read|
|---|---|---|
|raw|Lossless conversation|Everything|
|event|Event prose with time and provenance|Everything|
|atom|Independently written atomic prose|Everything|
|atomv|Factorized changes|Each versioned assertion|
|graph|Same changes|Directed temporal edges|
|versions|Same changes|Every materialized snapshot|
|unified|Source and factorized changes|Source followed by snapshots|
|raw_ce, raw_bm|Source|192 tokens using reranked or lexical pairs|
|recent|Source|192 tokens from the end|
|source_recent_ce|Source|Reranked pairs plus recency|
|event_ce, atom_ce|Standalone prose|192 tokens using reranked pairs|
|event_route|Source plus event view|Original turns selected using event votes|
|route|Source plus factorized changes|Original turns selected using version votes|

Source-retaining deployments pay the entire source cost. The standalone methods are deletion interventions. Full graph, versioned assertions and full versions share generation and storage. Only their presentation differs. The event and atom writers are adaptations of Study 3 using turn time and output citations. The pair retriever retains the prior shortlist and scorer but displays in time order and can skip oversized records. These changed interfaces preclude direct score comparisons with the LoCoMo results. [Prior study and published baselines](analysis/PRIOR.md).

## Writing back a decision

The reader receives earlier evidence and a new message. It can read, propose an edit, ask for clarification or declare missing information. A patch includes the predicted old and new value, cited turn scope, incoming message and predecessor link. The gate rejects missing values, unchanged strings and absent citation addresses. It checks for stale or colliding superseded links on subsequent edits using the same citation set. It does **not** know what the human intended, check a gold answer or use matching old strings as a proof. A wrong edit can commit. Each decision is serialized in a new packet, preserving old bytes. The [local service](service.py) can render the journal for a later read. The primary test checks a replayed request anchored to the correct old evidence. It does not prove downstream task completion or an actual order change.

For example, a request to increase a reservation to four while two people may not attend is a requested change. No reservation is made. The four-field reader cannot fully represent whether extra guests will in fact attend. The source text keeps the distinction recoverable.

The secondary read-after-write panel actually queries this state. All eligible original changes are followed by distinct old and current questions, regardless of whether the model succeeded on the initial change. The application can simply append the incoming utterance instead of trusting an explicit interpretation. We compare both, plus deletion of the new utterance. The test is one step long. Previous corrections in the histories are real, but the initial writers read each prefix in one pass. Streaming codec tests replay their emitted rows using only the previous packet plus each arriving report. This does not establish that a future-blind per-turn language writer would emit those same rows.

## Costs and risks

The minimum useful comparison is a vector of state bytes, decoded text, write tokens, retrieval computation, read tokens, errors and clarification turns. Packing overhead and prompt tokens are distinct. For R reads between writes, one way to reason about cost is write cost plus R times the read cost, with storage and user burden priced separately. We avoid assuming that CPU time, GPU tokens and a user's answer can share one universal exchange rate. The Pareto tables report which points survive different choices.

Retaining the source is particularly useful for novel questions and corrections. It also retains sensitive text. This study takes no position on retention permissions, redaction or deletion rights. Neither reversible compression nor the receipt gate is a privacy or correctness guarantee.
