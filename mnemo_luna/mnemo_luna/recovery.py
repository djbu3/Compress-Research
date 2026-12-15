"""Source-span lookup and component recovery for a single writer response.

A bad observation cannot become a less-qualified claim. Recovery discards that
observation and every dependent fact, then runs the original strict validator
over the survivors. No model call, fuzzy quote matching or invented reference.
"""
from __future__ import annotations

from collections import Counter, defaultdict, deque
from copy import deepcopy
from graphlib import CycleError, TopologicalSorter
import re

from pydantic import ValidationError

from .schema import (Entity, ExtractionError, Fact, Summary, _has_literal_name,
                     _source_evidence, extraction_schema, scoped_id, validate_extraction)
from .temporal import validate_report_date


# A segment is an exact contiguous slice, including original whitespace.
# Escaped turn IDs cannot contain a literal '#', so different occurrences of
# the same sentence and local IDs in different sessions remain distinguishable.
_BOUNDARY = re.compile(r"(?<=[.!?。！？])[^\S\r\n]+|(?:\r\n?|\n)+")
_PARTICLE = r"(?:에서|으로|에게|한테|부터|까지|는|은|이|가|을|를|의|에|로|와|과|도|만)"


def span_catalog(turns):
    """Build stable span IDs before extraction, and again on private replay."""
    spans = []
    seen = set()
    for turn in turns:
        sid, text = turn["id"], turn["content"]
        if sid in seen:
            raise ExtractionError("duplicate source in span catalog")
        seen.add(sid)
        start = 0
        ends = [m.end() for m in _BOUNDARY.finditer(text)]
        if not ends or ends[-1] != len(text):
            ends.append(len(text))
        for number, end in enumerate(ends, 1):
            spans.append({"id": f"{sid}#{number}", "source_id": sid, "text": text[start:end]})
            start = end
    return spans


def span_schema():
    """Writer schema. Only the historical ID field can name earlier evidence."""
    schema = extraction_schema()
    defs = schema["$defs"]
    defs["Evidence"] = {
        "type": "object", "additionalProperties": False, "required": ["span_id"],
        "properties": {"span_id": {"type": "string", "minLength": 1}},
    }
    for key, description in {
        "historical_span_ids": "Earlier source span IDs needed only for interpretation.",
        "unresolved_references": "Unresolved mentions from the current source, without guesses.",
    }.items():
        defs["Fact"]["properties"][key] = {
            "type": "array", "items": {"type": "string", "minLength": 1}, "description": description,
        }
    return schema


def _index(turns):
    return {span["id"]: {"source_id": span["source_id"], "quote": span["text"]}
            for span in span_catalog(turns) if span["text"].strip()}


def _history_index(history, session_id, reported_at):
    # The caller builds history within one user, restricted to earlier source
    # positions before ranking. Dates alone cannot disambiguate same-day turns.
    for turn in history:
        sid = turn.get("session_id")
        if sid == session_id or turn["id"] != scoped_id(sid, "turn", turn["dia_id"]):
            raise ExtractionError("invalid historical source namespace")
        when = validate_report_date(turn.get("reported_at"))
        if reported_at and when and when > reported_at:
            raise ExtractionError("future historical source")
    return _index(history)


class _Reject(ValueError):
    """Only constant reason codes, never user text, are put in recovery logs."""


def _evidence(rows, spans, sources, require_spans):
    if not isinstance(rows, list):
        raise _Reject("evidence_schema")
    result = []
    for entry in rows:
        if isinstance(entry, dict) and set(entry) == {"span_id"}:
            key = entry["span_id"]
            if not isinstance(key, str) or key not in spans:
                raise _Reject("unknown_span")
            entry = spans[key]
        elif require_spans:
            raise _Reject("expected_span")
        elif not isinstance(entry, dict) or set(entry) != {"source_id", "quote"} or not all(
            isinstance(v, str) for v in entry.values()
        ):
            raise _Reject("evidence_schema")
        if entry["source_id"] not in sources:
            raise _Reject("unknown_source")
        try:
            _source_evidence([entry], sources)
        except ExtractionError:
            raise _Reject("quote_mismatch") from None
        result.append(entry)
    return result


def _duplicates(rows):
    counts = Counter(row["id"] for row in rows
                     if isinstance(row, dict) and isinstance(row.get("id"), str))
    return {key for key, count in counts.items() if count > 1}


def _literal(name, source):
    """Allow an attached Korean particle only via its exact, whole source form."""
    if not name.strip():
        return None
    if _has_literal_name(name, source):
        return name
    match = re.search(r"(?<!\w)" + re.escape(name) + _PARTICLE + r"(?!\w)", source, re.I)
    return match.group() if match else None


def _entities(rows, turns, reject):
    source = "\n".join(t["speaker"] + "\n" + t["content"] for t in turns)
    duplicates = _duplicates(rows)
    entities = {}
    for i, row in enumerate(rows):
        try:
            ent = Entity.model_validate(row).model_dump()
        except ValidationError:
            reject("entity", i, "schema")
            continue
        key = ent["id"]
        if not key.strip() or key in duplicates or not ent["name"].strip():
            reject("entity", i, "duplicate_or_blank")
            continue
        aliases = []
        for j, alias in enumerate(ent["aliases"]):
            form = _literal(alias, source)
            if form:
                aliases.append(form)
            else:
                reject("alias", i, "unattested_alias", alias_index=j)
        name = _literal(ent["name"], source)
        if not name and not aliases:
            reject("entity", i, "unattested_name")
            continue
        if name and name != ent["name"] and name not in aliases:
            aliases.append(name)
        entities[key] = {**ent, "aliases": aliases}
    return entities


def _fact(row, entities, resolve, earlier):
    if not isinstance(row, dict):
        raise _Reject("schema")
    row = deepcopy(row)
    hist = row.pop("historical_span_ids", [])
    refs = row.pop("unresolved_references", [])
    for values in (hist, refs):
        if not isinstance(values, list) or any(not isinstance(x, str) or not x.strip() for x in values):
            raise _Reject("reference_schema")
    if any(key not in earlier for key in hist):
        raise _Reject("unknown_history")
    row["evidence"] = resolve(row.get("evidence"))
    row["context_evidence"] = resolve(row.get("context_evidence", []))
    for field in ("qualifiers", "links"):
        group = row.get(field, [])
        if not isinstance(group, list) or not all(isinstance(item, dict) for item in group):
            raise _Reject("schema")
        for item in group:
            item["evidence"] = resolve(item.get("evidence"))
    try:
        fact = Fact.model_validate(row).model_dump()
    except ValidationError:
        raise _Reject("schema") from None
    if (any(not fact[field].strip() for field in ("id", "predicate", "text"))
            or (fact["event_id"] is not None and not fact["event_id"].strip())
            or (fact["quantity"] and not fact["quantity"]["unit"].strip())):
        raise _Reject("blank_field")
    for field in ("subject", "object_entity"):
        if fact[field] is not None and fact[field] not in entities:
            raise _Reject("missing_entity")
    time = fact["event_time"]["expression"]
    if time is not None and (not time.strip() or not any(
        time in e["quote"] for e in fact["evidence"] + fact["context_evidence"]
    )):
        raise _Reject("unsupported_time")
    if any(link["target_fact_id"] == fact["id"] for link in fact["links"]):
        raise _Reject("self_link")
    return fact, {"historical_evidence": [earlier[key] for key in dict.fromkeys(hist)],
                  "unresolved_references": refs}


def _blocked(graph):
    """Nodes in or downstream of a cycle. Unrelated acyclic nodes remain usable."""
    sorter = TopologicalSorter(graph)
    try:
        sorter.prepare()
    except CycleError:
        pass
    blocked = set(graph)
    while sorter.is_active():
        ready = sorter.get_ready()
        blocked.difference_update(ready)
        sorter.done(*ready)
    return blocked


def _prune(facts, positions, reject):
    # Correction and anchor chains must each be acyclic. Reciprocal support
    # links are legal and therefore excluded from cycle detection.
    corrections, anchors = {}, {}
    dependents = defaultdict(set)
    for key, fact in facts.items():
        links = fact["links"]
        corrections[key] = {x["target_fact_id"] for x in links if x["relation"] == "corrects"}
        target = fact["event_time"]["anchor_fact_id"]
        anchors[key] = {target} if target is not None else set()
        for parent in anchors[key] | {x["target_fact_id"] for x in links}:
            dependents[parent].add(key)
    cycles = _blocked(corrections) | _blocked(anchors)
    queue = deque(sorted(cycles | (dependents.keys() - facts.keys())))
    while queue:
        key = queue.popleft()
        if key in facts:
            del facts[key]
            reject("fact", positions[key], "cycle" if key in cycles else "missing_dependency")
        queue.extend(sorted(dependents.pop(key, ())))


def recover_extraction(payload, turns, session_id, reported_at, *, history=(), require_spans=False):
    """Validate one complete JSON response, preserving unrelated valid records.

    History is an already scoped, chronologically eligible selection of raw
    prior turns. It can only support interpretation, never a new assertion.
    Legacy quote payloads are accepted for replay unless require_spans is set.
    """
    reported_at = validate_report_date(reported_at)
    history = list(history)
    earlier = _history_index(history, session_id, reported_at)
    spans = _index(turns)
    sources = {t["id"]: t for t in turns}
    issues = []

    def reject(component, index, reason, **details):
        issues.append(dict(component=component, index=index, reason=reason, **details))

    def resolve(rows):
        return _evidence(rows, spans, sources, require_spans)

    if not isinstance(payload, dict) or set(payload) - {"entities", "facts", "summary"}:
        reject("session", None, "schema")
        payload = {}
    rows = {}
    for field in ("entities", "facts"):
        if not isinstance(payload.get(field), list):
            reject(field, None, "schema")
            rows[field] = []
        else:
            rows[field] = payload[field]

    entities = _entities(rows["entities"], turns, reject)
    duplicates = _duplicates(rows["facts"])
    facts, positions, metadata = {}, {}, {}
    for i, row in enumerate(rows["facts"]):
        try:
            fact, extra = _fact(row, entities, resolve, earlier)
            key = fact["id"]
            if key in duplicates:
                raise _Reject("duplicate_id")
        except _Reject as exc:
            reject("fact", i, str(exc))
            continue
        facts[key] = fact
        positions[key] = i
        metadata[key] = extra
    _prune(facts, positions, reject)

    empty = {"text": "", "evidence": []}
    summary = payload.get("summary")
    try:
        if not isinstance(summary, dict):
            raise _Reject("schema")
        summary = Summary.model_validate({**summary, "evidence": resolve(summary.get("evidence"))}).model_dump()
        if summary["text"].strip() and not summary["evidence"]:
            raise _Reject("missing_evidence")
        # A generated rollup may repeat a quarantined claim as an assertion.
        if summary["text"] and (len(facts) != len(rows["facts"]) or not isinstance(payload.get("facts"), list)):
            raise _Reject("incomplete_facts")
    except (ValidationError, _Reject) as exc:
        reject("summary", None, str(exc) if isinstance(exc, _Reject) else "schema")
        summary = empty

    status = "partial" if issues else "full"
    if issues and not facts and not summary["text"].strip():
        status = "raw"
        entities = {}
    result = validate_extraction({"entities": list(entities.values()), "facts": list(facts.values()),
                                  "summary": summary}, turns, session_id, reported_at)
    for key, fact in zip(facts, result["facts"]):
        fact.update(metadata[key])
    if issues:
        result["warnings"].append(
            f"Extraction {status}. Quarantined {len(issues)} components. "
            "Check the original dialogue for missing claims and corrections."
        )
    result["recovery"] = {"status": status, "facts_extracted": len(rows["facts"]),
                          "facts_accepted": len(facts), "facts_rejected": len(rows["facts"]) - len(facts),
                          "quarantined": issues}
    return result
