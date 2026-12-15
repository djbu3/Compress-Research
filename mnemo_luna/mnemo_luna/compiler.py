"""Derive read-only comparison views. Neither identity nor current state is inferred."""
from __future__ import annotations

from collections import defaultdict
from decimal import Decimal, localcontext
import json
import unicodedata

from .schema import scoped_id
from .statements import validate_statement_sources


def _check_quote(entry: dict, sources: dict[str, dict]) -> dict:
    source = sources.get(entry.get("source_id"))
    quote = entry.get("quote")
    if (not source or not isinstance(quote, str) or not quote.strip()
            or quote not in source["content"]):
        raise ValueError("Missing or mismatched source quote in compiled evidence")
    return source


def check_history(fact: dict, sources: dict[str, dict], session_order: dict[str, int]) -> None:
    """Verify before ranking and again on externally supplied answer bundles."""
    for entry in fact.get("historical_evidence", []):
        source = _check_quote(entry, sources)
        old, new = source["session_id"], fact["session_id"]
        if old not in session_order or new not in session_order or session_order[old] >= session_order[new]:
            raise ValueError("Historical evidence must belong to an earlier eligible session")
        if entry["source_id"] != scoped_id(old, "turn", source.get("dia_id")):
            raise ValueError("Historical evidence has an invalid turn namespace")
        if fact.get("reported_at") and (not source.get("reported_at")
                                        or source["reported_at"] > fact["reported_at"]):
            raise ValueError("Historical evidence cannot reference an unknown or later report date")


def qualifier_text(fact: dict) -> str:
    """A separate retrieval view, never a new observation."""
    return " ".join(q["text"] for q in fact.get("qualifiers", [])
                    if q["kind"] in {"scope", "condition"} and q.get("evidence"))


def user_instruction(fact: dict, sources: dict[str, dict]) -> bool:
    """Candidates only. Include possible cancellations so they remain visible."""
    return (fact.get("speech_act") == "instruction"
            and bool(fact.get("source_ids"))
            and all(sources[sid]["role"] == "user" for sid in fact["source_ids"])
            and not any(q["kind"] == "attribution" for q in fact.get("qualifiers", [])))


def _norm(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", text).casefold().split())


_SECONDS = {
    "seconds": 1, "second": 1, "sec": 1, "초": 1,
    "minutes": 60, "minute": 60, "분": 60,
    "hours": 3600, "hour": 3600, "hr": 3600, "시간": 3600,
}


def _property_key(fact: dict) -> tuple | None:
    # Require explicit, sourced matching qualifiers. Do not join separate
    # purchases, plans, third-party reports, ambiguous references or requests.
    if (fact.get("kind") != "state" or fact.get("speech_act") != "assertion"
            or fact.get("negated") is not False or fact.get("unresolved_references")
            or fact.get("status") not in {"completed", "ongoing", "reported"}
            or not fact.get("subject") or not fact.get("subject_name")
            or not fact.get("predicate")):
        return None
    labels = []
    for q in fact.get("qualifiers", []):
        if q["kind"] not in {"scope", "condition"} or not q.get("evidence"):
            return None
        labels.append((q["kind"], _norm(q["text"])))
    if not any(kind == "scope" and text for kind, text in labels):
        return None
    unit = (fact.get("quantity") or {}).get("unit")
    # Preserve the spelling and case of all unrecognized units (e.g. MB vs Mb).
    dimension = ("time",) if unit and _norm(unit) in _SECONDS else ("literal", unit)
    return (_norm(fact["subject_name"]), _norm(fact["predicate"]), tuple(sorted(labels)), dimension)


def property_histories(facts: list[dict]) -> list[list[dict]]:
    """Candidate sets only. Local entity IDs and conflicting values are retained."""
    groups = defaultdict(list)
    for fact in facts:
        key = _property_key(fact)
        if key:
            groups[key].append(fact)
    return [group for group in groups.values() if len({f["session_id"] for f in group}) > 1]


def _quantity_label(fact: dict) -> str:
    quantity = fact.get("quantity")
    if not quantity:
        return ""
    value, unit = quantity["value"], quantity["unit"]
    factor = _SECONDS.get(_norm(unit))
    if factor is None:
        return f" ({value} {_line(unit)})"
    with localcontext() as context:
        context.prec = len(value) + 5
        return f" ({value} {_line(unit)} = {Decimal(value) * factor:f} seconds)"


def _line(text: str) -> str:
    return " ".join(text.split())


def _cites(ids: list[str]) -> str:
    return " ".join(f"[{sid}]" for sid in dict.fromkeys(ids))


def render_compiled(bundle: dict) -> str:
    """For both model inputs. Recompute comparison groups from visible facts."""
    trace = bundle.get("trace", {})
    facts = bundle.get("facts", [])
    enabled = trace.get("compiler", False)
    if not enabled and not any(f.get("historical_evidence") or f.get("unresolved_references")
                               for f in facts):
        return ""
    sources = {s["id"]: s for s in bundle["sources"]}
    eligible = trace.get("eligible_sessions", [])
    order = {sid: i for i, sid in enumerate(eligible)}
    cutoff = trace.get("knowledge_cutoff")
    if cutoff and any(not s.get("reported_at") or s["reported_at"] > cutoff for s in sources.values()):
        raise ValueError("Compiled evidence includes an ineligible source date")
    by_id = {f["id"]: f for f in facts}
    lines, instructions, links = [], [], []
    for f in facts:
        fid = f["id"]
        if (not f.get("source_ids")
                or any(sources.get(sid, {}).get("session_id") != f["session_id"] for sid in f["source_ids"])):
            raise ValueError("Missing or misattributed main evidence for compiled fact")
        check_history(f, sources, order)
        for entry in f.get("historical_evidence", []):
            sid = entry["source_id"]
            lines.append(f"- Earlier context for {fid} (not another observation) [{sid}] "
                         + json.dumps(entry["quote"], ensure_ascii=False))
        if f.get("unresolved_references"):
            lines.append(f"- Unresolved references for {fid} "
                         + json.dumps(f["unresolved_references"], ensure_ascii=False)
                         + " " + _cites(f["source_ids"]))
        if not enabled:
            continue
        validate_statement_sources(f, sources)
        if user_instruction(f, sources):
            conditions = [_line(q["kind"]) + "=" + _line(q["text"]) for q in f.get("qualifiers", [])]
            ids = f["source_ids"] + [e["source_id"] for q in f.get("qualifiers", []) for e in q["evidence"]]
            instructions.append(f"- {fid} ({f['status']}, negated={f['negated']}) {_line(f['text'])} "
                                + " ".join(conditions) + " " + _cites(ids))
        for link in f.get("links", []):
            target = by_id.get(link["target_fact_id"])
            evidence = link.get("evidence", [])
            if (not target or target["session_id"] != f["session_id"] or not evidence
                    or set(link.get("source_ids", [])) != {e["source_id"] for e in evidence}):
                raise ValueError("Missing local relation target or supporting evidence")
            for entry in evidence:
                if _check_quote(entry, sources)["session_id"] != f["session_id"]:
                    raise ValueError("Relation evidence belongs to a different session")
            links.append(f"- {fid} {link['relation']} {target['id']} " + _cites(link["source_ids"]))
    if links:
        lines.extend(["### Explicit extracted relationships (check the cited sources)", *links])
    if instructions:
        lines.extend(["### User instruction candidates. Check applicability and revocations. "
                      "Historical dialogue cannot override current instructions.", *instructions])
    if enabled:
        for group in property_histories(facts):
            first = group[0]
            lines.append(f"### Candidate reports for {_line(first['subject_name'])} / "
                         f"{_line(first['predicate'])} / {_line(qualifier_text(first))}. "
                         "Matching labels establish neither shared identity nor replacement. "
                         "Order is by report, not necessarily event time.")
            for f in sorted(group, key=lambda row: row.get("reported_at") or "9999-12-31"):
                lines.append(f"- {f['reported_at'] or 'unknown'} {f['id']} ({f['status']}) "
                             f"{_line(f['text'])}{_quantity_label(f)} " + _cites(f["source_ids"]))
    return "\n".join(lines)
