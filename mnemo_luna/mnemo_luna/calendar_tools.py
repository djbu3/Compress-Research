"""Optional, source-linked comparisons over normalized calendar windows only."""
from __future__ import annotations

from datetime import date
import re

from .statements import context_source_ids, validate_statement_sources
from .temporal import normalize_event_time


CALCULATION_RULES = """
You may also include a top-level "calculations" list in the same JSON response.
Each item has exactly {"operation":"date_difference","left":"<fact ID>","right":"<fact ID>"}.
Use two distinct retrieved fact IDs containing ::fact:, never turn IDs, numbers, dates or formulas.
Only select facts the question actually asks to compare. Leave [] if unsure.
date_difference computes elapsed days from left to right. date_compare orders left against right.
age_at_event needs an explicit date of birth on the left and that same person's event on the right.
window_contains asks if the left calendar window contains the right window. window_overlap checks
if the two calendar windows intersect. Neither establishes whether two events happened together.
Continue to cite original turn IDs in evidence records. Python performs the arithmetic.
"""
_OPS = ("date_difference", "date_compare", "age_at_event", "window_contains", "window_overlap")


def _operand(fid, facts, blocked, sources, cutoff, cites):
    """Follow local anchors. A valid dependent date cannot rescue an unsafe anchor."""
    root = facts[fid]
    seen = set()
    window = None
    while fid:
        if fid not in facts:
            raise ValueError("Unknown calendar anchor")
        if fid in seen:
            return None
        seen.add(fid)
        fact = facts[fid]
        event = fact.get("event_time") or {}
        primary = fact.get("source_ids", [])
        quotes = fact.get("evidence", [])
        validate_statement_sources(fact, sources)
        ids = [*primary, *context_source_ids(fact),
               *(e["source_id"] for e in fact.get("historical_evidence", []))]
        if any(i not in sources for i in ids):
            raise ValueError("Missing calendar source")
        if cutoff and any(not sources[i].get("reported_at") or sources[i]["reported_at"] > cutoff for i in ids):
            raise ValueError("Ineligible calendar source")
        cites.update(dict.fromkeys(ids))
        if (not primary or set(primary) != {e["source_id"] for e in quotes}
                or any(sources[i].get("session_id") != fact.get("session_id") for i in primary)
                or any(not e["quote"].strip() or e["quote"] not in sources[e["source_id"]]["content"]
                       for e in quotes)
                or not event.get("expression")
                or not any(event["expression"] in e["quote"] for e in quotes + fact.get("context_evidence", []))
                or fid in blocked or fact.get("session_id") != root.get("session_id")
                or fact.get("status") not in ("completed", "reported", "ongoing")
                or fact.get("kind") not in ("event", "state") or fact.get("speech_act") != "assertion"
                or fact.get("negated") is not False or fact.get("unresolved_references")
                or any(q["kind"] != "scope" for q in fact.get("qualifiers", []))
                or event.get("ambiguous") is not False or event.get("precision") not in
                ("day", "week", "month", "year", "range")):
            return None
        try:
            start, end = date.fromisoformat(event["start"]), date.fromisoformat(event["end"])
        except (ValueError, TypeError, KeyError):
            return None
        if start > end or (event.get("anchor_scope") == "fact" and not event.get("anchor_fact_id")):
            return None
        window = window or (start, end)
        fid = event.get("anchor_fact_id")
    return window


def _compare(op, left, right, x, y):
    if not x or not y:
        return "unknown (unresolved or ineligible evidence)"
    a, b = x
    c, d = y
    if op == "window_contains":
        return "yes" if a <= c <= d <= b else "no"
    if op == "window_overlap":
        return "yes" if a <= d and c <= b else "no"
    if op == "date_compare":
        if a == b == c == d:
            return "same day"
        return "before" if b < c else "after" if d < a else "unknown (overlapping windows)"
    if op == "age_at_event":
        # A named birthday party, inferred birth year, or matching names across
        # sessions are insufficient. Require a shared local subject and a dated birth.
        expr = left["event_time"]["expression"]
        birth = normalize_event_time(expr, None)
        if (not left.get("subject") or left["subject"] != right.get("subject")
                or left.get("session_id") != right.get("session_id") or a != b or c < a
                or birth["precision"] != "day" or birth["start"] != a.isoformat()
                or not re.fullmatch(r"born|was born|date of birth|dob|birth(?: date)?|태어나다|출생(?:일)?",
                                    left.get("predicate", "").replace("_", " ").strip(), re.I)
                or not any(expr in e["quote"] and re.search(r"\b(?:born|date of birth|dob)\b|태어|출생",
                                                           e["quote"], re.I) for e in left["evidence"])):
            return "unknown (requires an explicit birth date and the same subject)"

        def age(day):
            return day.year - a.year - ((day.month, day.day) < (a.month, a.day))
        lo, hi = age(c), age(d)
        units = "completed years (Feb 29 anniversary on March 1 in non-leap years)"
    else:
        lo, hi = (c - b).days, (d - a).days
        units = "elapsed days (right minus left)"
    return f"{lo} {units}" if lo == hi else f"{lo} to {hi} {units} (outer bounds)"


def render_calculations(plans, bundle) -> str:
    """Evaluate a closed list of operations. Invalid plan shape or IDs fail validation."""
    if not isinstance(plans, list):
        raise ValueError("Calendar calculations must be a list")
    if not plans:
        return ""
    facts = {f["id"]: f for f in bundle.get("facts", [])}
    sources = {s["id"]: s for s in bundle.get("sources", [])}
    if len(facts) != len(bundle.get("facts", [])) or len(sources) != len(bundle.get("sources", [])):
        raise ValueError("Duplicate calendar operand or source ID")
    cutoff = bundle.get("trace", {}).get("knowledge_cutoff")
    blocked = {key for fid, f in facts.items() for link in f.get("links", [])
               if link["relation"] in ("contradicts", "corrects") for key in (fid, link["target_fact_id"])}
    lines = ["## Calendar arithmetic on selected event dates. Verify operand choice against the question.",
             "Inclusive window comparisons do not establish simultaneous events or continuous activity."]
    for row in plans:
        if (not isinstance(row, dict) or set(row) != {"operation", "left", "right"}
                or row["operation"] not in _OPS or row["left"] == row["right"]
                or any(not isinstance(i, str) or i not in facts for i in (row["left"], row["right"]))):
            raise ValueError("Invalid calendar operation or retrieved fact ID")
        op, left, right = row["operation"], row["left"], row["right"]
        cites = {}
        x, y = (_operand(fid, facts, blocked, sources, cutoff, cites) for fid in (left, right))
        result = _compare(op, facts[left], facts[right], x, y)
        lines.append(f"- {op}({left}, {right}) = {result} " + " ".join(f"[{i}]" for i in cites))
    return "\n".join(lines)
