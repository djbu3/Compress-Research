"""Original-question retrieval with explicit, source-preserving expansion.

All operations in this module are deterministic except an optional embedding
service. No generative model is called. Retrieved facts remain assertions from
the stored extraction; graph traversal is not a claim that an assertion is true.
"""

from __future__ import annotations

from collections import Counter, defaultdict, deque
from datetime import date
import math
import re
from typing import Any, Protocol

import numpy as np

from .compiler import check_history, property_histories, qualifier_text, user_instruction
from .statements import context_source_ids, validate_statement_sources


class Embedder(Protocol):
    def embed(self, texts: list[str]) -> list[list[float]]: ...


def tokenize(text: str) -> list[str]:
    """Keep Unicode words, negation words, numbers, and internal punctuation."""
    return re.findall(r"\w+(?:[.'’\-]\w+)*", text.casefold(), flags=re.UNICODE)


class BM25:
    """Small postings index with positive Robertson IDF and stable tie handling."""

    def __init__(self, texts: list[str], k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        tokens = [tokenize(text) for text in texts]
        self.lengths = np.array([len(row) for row in tokens], dtype=float)
        self.size = len(tokens)
        self.average = float(self.lengths.mean()) if self.size else 0.0
        self.postings: dict[str, list[tuple[int, int]]] = defaultdict(list)
        for index, row in enumerate(tokens):
            for term, frequency in Counter(row).items():
                self.postings[term].append((index, frequency))

    def score(self, query: str) -> np.ndarray:
        scores = np.zeros(self.size, dtype=float)
        if not self.average:
            return scores
        for term, query_frequency in Counter(tokenize(query)).items():
            postings = self.postings.get(term, [])
            if not postings:
                continue
            idf = math.log1p((self.size - len(postings) + 0.5) / (len(postings) + 0.5))
            for index, frequency in postings:
                denominator = frequency + self.k1 * (
                    1 - self.b + self.b * self.lengths[index] / self.average
                )
                scores[index] += query_frequency * idf * frequency * (self.k1 + 1) / denominator
        return scores


def _iso_day(value: Any, field: str) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise ValueError(f"{field} must be an ISO date (YYYY-MM-DD) or null")
    date.fromisoformat(value)
    return value


def _source_ids(record: dict[str, Any]) -> list[str]:
    ids = record.get("source_ids")
    if ids is None:
        ids = [entry["source_id"] for entry in record.get("evidence", [])]
    return list(dict.fromkeys(ids))


def _fact_search_text(fact: dict[str, Any]) -> str:
    # Index labels for recall, but never render a search hint as another fact.
    fields = [fact["text"], fact.get("subject_name"), fact.get("predicate"),
              fact.get("object_name"), fact.get("object_text")]
    event = fact.get("event_time") or {}
    fields.extend([event.get("expression"), event.get("canonical_expression"), event.get("start"), event.get("end")])
    quantity = fact.get("quantity")
    if quantity:
        fields.extend([str(quantity.get("value", "")), quantity.get("unit")])
    return " ".join(str(value) for value in fields if value)


def build_items(sessions: list[dict[str, Any]], *, compiler: bool = False) -> list[dict[str, Any]]:
    """Build search views; canonical IDs distinguish facts from their QA views.

    Raw occurrences are never collapsed by text. Two sessions saying the same
    sentence can describe two events. The caller supplies normalized sessions.
    """
    items: list[dict[str, Any]] = []
    seen_facts: set[str] = set()
    history = {}
    session_order = {}
    for session in sessions:
        sid = session["session_id"]
        if sid in session_order:
            raise ValueError(f"Duplicate session ID: {sid}")
        session_order[sid] = len(session_order)
        entities = {entity["id"]: entity for entity in session.get("entities", [])}
        turns = sorted(session.get("turns", []), key=lambda row: row["position"])
        local_sources = {turn["id"] for turn in turns}
        local_source_map = {turn["id"]: turn for turn in turns}
        declared = session.get("provenance", {}).get("history_source_ids")
        allowed_history = None if declared is None else set(declared)
        if len(local_sources) != len(turns) or not local_sources.isdisjoint(history):
            raise ValueError("Source IDs must be unique across stored sessions")
        for turn in turns:
            items.append({
                "id": f"raw:{turn['id']}", "canonical_id": f"raw:{turn['id']}",
                "text": f"{turn['speaker']}: {turn['content']}", "kind": "raw_turn",
                "session_id": sid, "source_ids": [turn["id"]],
            })
        for first, second in zip(turns, turns[1:]):
            pair_id = f"exchange:{first['id']}|{second['id']}"
            items.append({
                "id": pair_id, "canonical_id": pair_id, "kind": "exchange",
                "session_id": sid, "source_ids": [first["id"], second["id"]],
                "text": (f"{first['speaker']}: {first['content']}\n"
                         f"{second['speaker']}: {second['content']}"),
            })
        for fact in session.get("facts", []):
            fid = fact["id"]
            if fid in seen_facts:
                raise ValueError(f"Duplicate fact ID: {fid}")
            seen_facts.add(fid)
            sources = _source_ids(fact)
            if not sources or not set(sources).issubset(local_sources):
                raise ValueError(f"Fact {fid} lacks valid source turns in its session")
            # Required context is local, exact source material. It is not added
            # to ranking text or treated as another event/independent claim.
            validate_statement_sources(fact, local_source_map)
            if fact.get("historical_evidence"):
                if allowed_history is not None and any(e["source_id"] not in allowed_history
                                                       for e in fact["historical_evidence"]):
                    raise ValueError("Historical evidence is outside the writer's original selection")
                check_history({**fact, "session_id": sid, "reported_at": session.get("reported_at")},
                              history, session_order)
            base = {
                "canonical_id": f"fact:{fid}", "session_id": sid,
                "source_ids": sources, "fact_id": fid,
            }
            entity_terms = []
            for entity_id in (fact.get("subject"), fact.get("object_entity")):
                entity = entities.get(entity_id, {})
                entity_terms.extend([entity.get("name", ""), *entity.get("aliases", [])])
            # Aliases enrich this declared entity's search text only. They do not
            # resolve identities or pull every similarly named record into context.
            search_text = " ".join([_fact_search_text(fact), *entity_terms]).strip()
            items.append({**base, "id": f"fact:{fid}", "kind": "fact",
                          "text": search_text})
            hint = " ".join(str(value) for value in (
                "What is recorded about", fact.get("subject_name"),
                fact.get("predicate"), fact.get("object_name"), fact.get("object_text"),
                "?", fact["text"],
            ) if value)
            items.append({**base, "id": f"query:{fid}", "kind": "fact_query", "text": hint})
            if compiler and (extra := qualifier_text(fact)):
                # Keep the same canonical ID as the fact. Search the trigger
                # independently of the required action.
                items.append({**base, "id": f"scope:{fid}", "kind": "qualifier",
                              "text": extra})
        for turn in turns:
            history[turn["id"]] = {"content": turn["content"], "session_id": sid,
                                   "dia_id": turn.get("dia_id"), "reported_at": session.get("reported_at")}
        summary = session.get("summary") or {}
        if summary.get("text"):
            sources = _source_ids(summary)
            if not sources or not set(sources).issubset(local_sources):
                raise ValueError(f"Session {sid} summary lacks valid source turns")
            items.append({
                "id": f"summary:{sid}", "canonical_id": f"summary:{sid}",
                "text": summary["text"], "kind": "summary", "session_id": sid,
                "source_ids": sources,
            })
    return items


def _canonical_order(items: list[dict[str, Any]], scores: np.ndarray) -> list[str]:
    best: dict[str, float] = {}
    for item, score in zip(items, scores):
        if score > 0:
            key = item["canonical_id"]
            best[key] = max(best.get(key, 0.0), float(score))
    return sorted(best, key=lambda key: (-best[key], key))


def _dense_scores(embedder: Embedder, texts: list[str], query: str) -> np.ndarray:
    document_vectors = np.asarray(embedder.embed(texts), dtype=float)
    query_vectors = np.asarray(embedder.embed([query]), dtype=float)
    if document_vectors.ndim != 2 or document_vectors.shape[0] != len(texts):
        raise ValueError("Embedding service returned a different document count")
    if (query_vectors.ndim != 2 or query_vectors.shape[0] != 1
            or query_vectors.shape[1] != document_vectors.shape[1]
            or not document_vectors.shape[1]):
        raise ValueError("Embedding dimensions do not match")
    if not np.isfinite(document_vectors).all() or not np.isfinite(query_vectors).all():
        raise ValueError("Embedding service returned non-finite vectors")
    document_norms = np.linalg.norm(document_vectors, axis=1)
    query_norm = np.linalg.norm(query_vectors[0])
    if np.any(document_norms == 0) or query_norm == 0:
        raise ValueError("Embedding service returned an empty direction")
    return (document_vectors / document_norms[:, None]) @ (query_vectors[0] / query_norm)


_FUNCTION_WORDS = frozenset("""
    a about all an and are as at be been before after by can could did do does for from
    had has have he her here his how i if in is it just me my of on one or our please
    she should tell that the their them then there these they this to use used was we were
    what when where which who why will with would you your
""".split())


def _keywords(text: str) -> set[str]:
    return set(tokenize(text)) - _FUNCTION_WORDS


def _session_backfill(order, canonical, k, keywords):
    """Recover overlooked sessions using slots vacated by duplicate source views.

    Removing a raw turn or exchange is permissible only if every single one
    of its original source IDs will still be represented. Facts and summaries
    remain in place, regardless of shared sources. No low-ranked matches
    without a topical anchor are admitted just for session diversity.
    """
    initial = order[:k]
    counts = Counter(sid for key in initial for sid in canonical[key]["source_ids"])
    present = {canonical[key]["session_id"] for key in initial}
    removable = []
    if keywords and len(order) > k:
        for key in reversed(initial):
            item = canonical[key]
            if item["kind"] in {"raw_turn", "exchange"} and all(counts[s] > 1 for s in item["source_ids"]):
                removable.append(key)
                counts.subtract(item["source_ids"])
    added, new_sessions = [], []
    if removable:
        best = {}
        others = []
        for key in order[k:]:
            item = canonical[key]
            if all(counts[s] for s in item["source_ids"]) or not keywords.intersection(tokenize(item["text"])):
                continue
            sid = item["session_id"]
            if sid not in present and sid not in best:
                best[sid] = key
                if len(best) == len(removable):
                    break
            else:
                others.append(key)
        for key in [*best.values(), *others]:
            item = canonical[key]
            if all(counts[s] for s in item["source_ids"]):
                continue
            if item["session_id"] not in present:
                new_sessions.append(item["session_id"])
                present.add(item["session_id"])
            added.append(key)
            counts.update(item["source_ids"])
            if len(added) == len(removable):
                break
    removed = removable[:len(added)]
    omit = set(removed)
    return [key for key in initial if key not in omit] + added, {
        "compiler_redundant_ids": removed, "compiler_added_ids": added,
        "compiler_new_sessions": new_sessions,
    }


def retrieve(
    sessions: list[dict[str, Any]], query: str, *, embedder: Embedder | None = None,
    k: int = 40, neighbor_turns: int = 1, as_of: str | None = None, compiler: bool = False, lexical: bool = False,
) -> dict[str, Any]:
    """Retrieve, then recover source dialogue and explicitly related local facts.

    ``k`` limits ranked search units, not support needed to interpret those units.
    All expansion is reported. ``as_of`` is a *knowledge* date, applied to report
    dates before indexing, embeddings, link expansion, and source recovery.
    """
    if not isinstance(query, str) or not query.strip():
        raise ValueError("query must be a nonempty string")
    if type(compiler) is not bool:
        raise ValueError("compiler must be a boolean")
    if type(k) is not int or k < 1:
        raise ValueError("k must be a positive integer")
    if type(neighbor_turns) is not int or neighbor_turns < 0:
        raise ValueError("neighbor_turns must be a nonnegative integer")
    cutoff = _iso_day(as_of, "as_of")
    eligible: list[dict[str, Any]] = []
    excluded_future: list[str] = []
    excluded_unknown: list[str] = []
    warnings: list[str] = []
    for session in sessions:
        reported = _iso_day(session.get("reported_at"), "reported_at")
        sid = session["session_id"]
        if cutoff and reported is None:
            excluded_unknown.append(sid)
        elif cutoff and reported > cutoff:
            excluded_future.append(sid)
        else:
            eligible.append(session)
            warnings.extend(str(value) for value in session.get("warnings", []))
    if excluded_unknown:
        warnings.append("Sessions with unknown report dates were excluded by the knowledge cutoff.")

    if compiler or any(f.get("historical_evidence") for s in eligible for f in s.get("facts", [])):
        for identity in ("user_id", "history_id"):
            if len({s.get(identity) for s in eligible}) > 1:
                raise ValueError("Compilation requires a single user history")
    items = build_items(eligible, compiler=compiler)
    canonical: dict[str, dict[str, Any]] = {}
    for item in items:
        # A fact's canonical display is its factual view, never the search hint.
        canonical.setdefault(item["canonical_id"], item)
    if type(lexical) is not bool:
        raise ValueError("lexical must be a boolean")
    from .lexical import lexical_scores
    texts = [item["text"] for item in items]
    scores = lexical_scores(texts, query) if lexical else BM25(texts).score(query)
    sparse_order = _canonical_order(items, scores)
    dense_order: list[str] = []
    if embedder is not None and items:
        dense_order = _canonical_order(items, _dense_scores(embedder, [item["text"] for item in items], query))
    fused: dict[str, float] = defaultdict(float)
    for order in (sparse_order, dense_order):
        for rank, key in enumerate(order, 1):
            fused[key] += 1.0 / (60 + rank)
    order = sorted(fused, key=lambda key: (-fused[key], key))
    extra_trace = {}
    if compiler:
        keywords = _keywords(query)
        ranked, extra_trace = _session_backfill(order, canonical, k, keywords)
        extra_trace["compiler"] = True
    else:
        ranked = order[:k]
    if lexical:
        extra_trace["lexical"] = True
    selected = [{**canonical[key], "score": fused[key]} for key in ranked]

    all_sources: dict[str, dict[str, Any]] = {}
    all_facts: dict[str, dict[str, Any]] = {}
    fact_order: dict[str, tuple[int, int]] = {}
    session_sources: dict[str, list[str]] = {}
    event_members: dict[tuple[str, str], list[str]] = defaultdict(list)
    reverse_links: dict[str, list[str]] = defaultdict(list)
    for session_number, session in enumerate(eligible):
        sid = session["session_id"]
        turns = sorted(session.get("turns", []), key=lambda row: row["position"])
        session_sources[sid] = [turn["id"] for turn in turns]
        for turn in turns:
            all_sources[turn["id"]] = {
                **turn, "session_id": sid, "reported_at": session.get("reported_at"),
            }
        for number, fact in enumerate(session.get("facts", [])):
            fid = fact["id"]
            all_facts[fid] = {**fact, "session_id": sid, "reported_at": session.get("reported_at")}
            fact_order[fid] = session_number, number
            if fact.get("event_id"):
                event_members[(sid, fact["event_id"])].append(fid)
            for link in fact.get("links", []):
                if link.get("relation") in {"corrects", "contradicts", "same_event"}:
                    reverse_links[link["target_fact_id"]].append(fid)
            temporal_target = (fact.get("event_time") or {}).get("anchor_fact_id")
            if temporal_target:
                reverse_links[temporal_target].append(fid)

    direct_sources = {source for item in selected for source in item["source_ids"]}
    directly_selected = {item["fact_id"] for item in selected if item.get("fact_id")}
    promoted = {fid for fid, fact in all_facts.items()
                if direct_sources.intersection(_source_ids(fact))} - directly_selected
    needed_facts = directly_selected | promoted
    if compiler:
        # Trigger matches are support for a request even if the user did not
        # restate the desired action. Exact topical anchors avoid adding every
        # weak positive cosine as a user instruction. The normal dense search
        # can still recover paraphrases through each separate qualifier view.
        trigger_ids = {fid for fid, fact in all_facts.items()
                       if user_instruction(fact, all_sources)
                       and keywords.intersection(_keywords(qualifier_text(fact)))}
        needed_facts.update(trigger_ids)
        peers = set()
        for group in property_histories(list(all_facts.values())):
            ids = {f["id"] for f in group}
            if ids & needed_facts:
                peers.update(ids - needed_facts)
        needed_facts.update(peers)
        extra_trace["compiler_instruction_ids"] = sorted(trigger_ids)
        extra_trace["compiler_property_peers"] = sorted(peers)
    queue = deque(sorted(needed_facts, key=lambda fid: fact_order[fid]))
    event_added: set[str] = set()
    link_added: set[str] = set()
    while queue:
        fid = queue.popleft()
        fact = all_facts[fid]
        peers = event_members.get((fact["session_id"], fact.get("event_id")), [])
        for peer in peers:
            if peer not in needed_facts:
                needed_facts.add(peer)
                event_added.add(peer)
                queue.append(peer)
        targets = [link["target_fact_id"] for link in fact.get("links", [])]
        temporal_target = (fact.get("event_time") or {}).get("anchor_fact_id")
        if temporal_target:
            targets.append(temporal_target)
        targets.extend(reverse_links.get(fid, []))
        for target in targets:
            if target not in all_facts:
                warnings.append(f"Explicit link target {target} is unavailable in the eligible sessions.")
                continue
            if target not in needed_facts:
                needed_facts.add(target)
                link_added.add(target)
                queue.append(target)

    needed_sources = set(direct_sources)
    statement_sources: set[str] = set()
    facts = []
    for fid in sorted(needed_facts, key=lambda key: fact_order[key]):
        fact = all_facts[fid]
        needed_sources.update(_source_ids(fact))
        statement_sources.update(context_source_ids(fact))
        needed_sources.update(context_source_ids(fact))
        visible_links = []
        for link in fact.get("links", []):
            link_sources = _source_ids(link)
            if link["target_fact_id"] not in needed_facts or not set(link_sources).issubset(all_sources):
                warnings.append(f"A link on {fid} could not be supported within the eligible sources.")
                continue
            needed_sources.update(link_sources)
            visible_links.append(link)
        temporal = dict(fact.get("event_time") or {})
        anchor_id = temporal.get("anchor_fact_id")
        if anchor_id and anchor_id not in needed_facts:
            temporal.update(start=None, end=None, precision="unknown", ambiguous=True,
                            anchor_fact_id=None, resolution_method="typed_unresolved",
                            note="Temporal anchor is absent from eligible evidence.")
            warnings.append(f"A temporal anchor on {fid} is unavailable.")
        facts.append({**fact, "links": visible_links, "event_time": temporal})
    exact_sources = set(needed_sources)
    for sid, ids in session_sources.items():
        for index, source in enumerate(ids):
            if source in exact_sources:
                needed_sources.update(ids[max(0, index - neighbor_turns):index + neighbor_turns + 1])
    # These are interpretation dependencies only. They must never promote
    # other facts, change reporters, or trigger further neighbor expansion.
    historical = {e["source_id"] for fact in facts for e in fact.get("historical_evidence", [])}
    if historical or compiler:
        extra_trace["historical_context_source_ids"] = sorted(historical)
        needed_sources.update(historical)
    # No neighbor expansion repeats, and no source lookup can leave the eligible map.
    sources = [all_sources[source] for ids in session_sources.values() for source in ids if source in needed_sources]
    summary_sessions = {item["session_id"] for item in selected if item["kind"] == "summary"}
    summaries = [{**session["summary"], "session_id": session["session_id"],
                  "reported_at": session.get("reported_at")}
                 for session in eligible if session["session_id"] in summary_sessions]
    return {
        "items": selected, "facts": facts, "sources": sources, "summaries": summaries,
        "warnings": list(dict.fromkeys(warnings)),
        "trace": {
            "retrieval_mode": "hybrid_rrf" if embedder is not None else "bm25",
            "rrf_constant": 60, "knowledge_cutoff": cutoff,
            "eligible_sessions": [session["session_id"] for session in eligible],
            "excluded_future_sessions": excluded_future, "excluded_unknown_date_sessions": excluded_unknown,
            "indexed_views": len(items), "canonical_search_units": len(canonical),
            "sparse_candidates": len(sparse_order), "dense_candidates": len(dense_order),
            "requested_k": k, "ranked_items": len(selected),
            "direct_fact_ids": sorted(directly_selected), "source_promoted_fact_ids": sorted(promoted),
            "event_peer_fact_ids": sorted(event_added), "linked_fact_ids": sorted(link_added),
            "support_source_ids": sorted(exact_sources),
            "statement_context_source_ids": sorted(statement_sources),
            "neighbor_source_ids": sorted(needed_sources - exact_sources - historical),
            **extra_trace,
            "source_count": len(sources), "fact_count": len(facts), "evidence_exhaustive": False,
        },
    }
