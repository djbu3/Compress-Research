"""Conservative memory semantics and auditable calculations.

This is a new implementation, not a copy of mnemo.  Source IDs identify bank
occurrences; they do not prove that a sentence is true.  Ledger validation checks
schema, source existence, and verbatim quotes only.  A separate semantic
verifier must establish entailment, inclusion decisions, and completeness.
"""

from __future__ import annotations

import calendar
from collections import Counter
from copy import deepcopy
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
import hashlib
import json
import math
import re
from typing import Any

from .dates import wall_time


STATUSES = {"reported", "planned", "completed", "cancelled", "uncertain"}
OPERATIONS = {"count", "sum", "lookup", "timeline"}
WEEKDAYS = {name.lower(): i for i, name in enumerate(calendar.day_name)}


def _digest(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":"), default=str).encode()).hexdigest()


def normalize_bank(raw: list[dict]) -> list[dict]:
    """Preserve source data and assign stable, unique occurrence IDs.

    Missing IDs get local occurrence identifiers.  Duplicate legacy IDs get
    deterministic suffixes; their original IDs are preserved in metadata.
    No turn citation or supporting span is invented.
    """
    if not isinstance(raw, list):
        raise ValueError("A memory bank must be a list")
    preliminary = []
    for position, item in enumerate(raw):
        if not isinstance(item, dict):
            raise ValueError(f"Bank item {position} is not an object")
        memory = item.get("memory", item.get("text", item.get("content")))
        if not isinstance(memory, str):
            raise ValueError(f"Bank item {position} has no text memory")
        metadata = item.get("metadata") or {}
        if not isinstance(metadata, dict):
            raise ValueError(f"Bank item {position} metadata is not an object")
        identifier = item.get("id")
        if identifier is None or identifier == "":
            identifier = "source_" + _digest([position, memory, metadata])[:20]
        else:
            identifier = str(identifier)
        result = deepcopy(item)
        result.update(id=identifier, memory=memory, metadata=deepcopy(metadata))
        preliminary.append(result)
    counts = Counter(item["id"] for item in preliminary)
    reserved = set(counts)
    occurrences: Counter = Counter()
    used: set[str] = set()
    for item in preliminary:
        original = item["id"]
        occurrences[original] += 1
        if counts[original] > 1:
            identifier = f"{original}::occ:{occurrences[original]}"
            while identifier in reserved or identifier in used:
                identifier += ":duplicate"
            item["id"] = identifier
            item["metadata"].setdefault("original_id", original)
        used.add(item["id"])
    return preliminary


def remove_profile_updates(bank: list[dict]) -> list[dict]:
    """Ablate synthetic update cards; keep source facts and source turns.

    This removes all cards of the legacy synthetic kind, including any valid
    ones.  It is an explicit research ablation, not a semantic classifier.
    """
    return [deepcopy(item) for item in bank
            if (item.get("metadata") or {}).get("subtype") != "profile_update"
            and (item.get("metadata") or {}).get("type") != "update_card"]


def source_catalog(bank: list[dict]) -> dict[str, dict]:
    """Return original text and metadata keyed by unique occurrence ID."""
    result = {}
    for item in bank:
        identifier = str(item["id"])
        if identifier in result:
            raise ValueError("Duplicate occurrence ID; normalize the bank first")
        metadata = deepcopy(item.get("metadata") or {})
        original = metadata.get("memory_original", item["memory"])
        if not isinstance(original, str):
            raise ValueError("Original source text must be a string")
        result[identifier] = {"id": identifier, "memory": original,
                              "metadata": metadata}
    return result


_TEMPORAL = re.compile(
    r"\b(?:"
    r"(?:last|this|next)\s+(?:weekend|week|month|year)"
    r"|(?:last|next)\s+(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)"
    r"|yesterday|today|tomorrow"
    r"|(?:a\s+)?(?:few|several|couple(?:\s+of)?)\s+(?:days?|weeks?|months?|years?)\s+ago"
    r"|recently|the\s+other\s+day|a\s+while\s+ago"
    r")\b", re.IGNORECASE)


def _period(expression: str, anchor: date) -> dict:
    """Resolve only explicit day arithmetic or documented calendar periods."""
    expr = " ".join(expression.lower().split())
    result = {"expression": expression, "anchor": anchor.isoformat(),
              "anchor_kind": "session_date", "start": None, "end": None,
              "precision": None, "ambiguous": False,
              "interpretation": "calendar_convention"}
    if expr in ("yesterday", "today", "tomorrow"):
        day = anchor + timedelta(days={"yesterday": -1, "today": 0, "tomorrow": 1}[expr])
        result.update(start=day.isoformat(), end=day.isoformat(), precision="day",
                      interpretation="relative_day")
        return result
    match = re.fullmatch(r"(last|this|next) (weekend|week|month|year)", expr)
    if match:
        direction, unit = match.groups()
        delta = {"last": -1, "this": 0, "next": 1}[direction]
        if unit == "weekend":
            result.update(precision="weekend", ambiguous=True,
                          interpretation="unresolved",
                          reason="Weekend reference requires source context; no day is guessed")
            return result
        if unit == "week":
            start = anchor - timedelta(days=anchor.weekday()) + timedelta(weeks=delta)
            end = start + timedelta(days=6)
        elif unit == "month":
            month_number = anchor.year * 12 + anchor.month - 1 + delta
            year, month = divmod(month_number, 12)
            start = date(year, month + 1, 1)
            end = date(year, month + 1, calendar.monthrange(year, month + 1)[1])
        else:
            start, end = date(anchor.year + delta, 1, 1), date(anchor.year + delta, 12, 31)
        result.update(start=start.isoformat(), end=end.isoformat(), precision=unit)
        if unit == "week":
            result["convention"] = "Monday through Sunday"
        return result
    match = re.fullmatch(r"(last|next) (\w+)", expr)
    if match and match[2] in WEEKDAYS:
        day_number = WEEKDAYS[match[2]]
        if match[1] == "last":
            day = anchor - timedelta(days=(anchor.weekday() - day_number) % 7 or 7)
        else:
            day = anchor + timedelta(days=(day_number - anchor.weekday()) % 7 or 7)
        result.update(start=day.isoformat(), end=day.isoformat(), precision="day",
                      convention="Strictly previous/next named weekday; verify conversational usage")
        return result
    result.update(ambiguous=True, interpretation="unresolved",
                  reason="Vague recency or approximate quantity; no numerical date is guessed")
    return result


def annotate_item(item: dict) -> dict:
    """Add temporal metadata while preserving ``memory`` byte-for-byte.

    The caller must supply a trustworthy source session_date.  The helper does
    not infer anchors from dates in prose.  Calendar interpretations remain
    annotations, not replacements of the source's wording or new facts.
    """
    result = deepcopy(item)
    metadata = result.setdefault("metadata", {})
    if metadata.get("subtype") == "profile_update" or metadata.get("type") == "update_card":
        metadata["temporal_annotation_status"] = "requires_individual_source_anchors"
        return result
    if metadata.get("session_date_verified") is False:
        metadata["temporal_annotation_status"] = "unverified_anchor"
        return result
    raw_anchor = metadata.get("session_date")
    if not isinstance(raw_anchor, str):
        return result
    try:
        anchor = wall_time(raw_anchor).date()
    except (ValueError, TypeError):
        return result
    source = metadata.get("memory_original", result.get("memory", ""))
    if not isinstance(source, str):
        raise ValueError("Memory text must be a string")
    annotations = []
    for match in _TEMPORAL.finditer(source):
        try:
            annotation = _period(match.group(), anchor)
        except (ValueError, OverflowError):
            annotation = {"expression": match.group(), "anchor": anchor.isoformat(),
                          "start": None, "end": None, "precision": None,
                          "ambiguous": True, "interpretation": "unresolved",
                          "reason": "Date is outside the supported calendar range"}
        annotation["span"] = {"start": match.start(), "end": match.end()}
        annotations.append(annotation)
    if annotations:
        metadata["temporal_annotations"] = annotations
        metadata["temporal_annotation_version"] = "precision-preserving-v1"
    return result


def _number(value: Any) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, (int, float, Decimal)):
        raise ValueError("Ledger value must be a JSON number")
    try:
        result = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError("Invalid ledger number") from exc
    if not result.is_finite():
        raise ValueError("Ledger value must be finite")
    return result


def validate_ledger(ledger: dict, bank: list[dict]) -> dict:
    """Validate syntax, source references, and exact quotes, not entailment.

    Each row requires ``claim``, ``source_ids``, ``quotes`` (objects containing
    source_id/text), ``status``, and explicit booleans ``include``/``in_scope``.
    A quote must cover every cited source.  The claim's actual meaning, assigned
    entity/event identities, amounts, and completeness require semantic review.
    """
    if not isinstance(ledger, dict) or ledger.get("operation") not in OPERATIONS:
        raise ValueError("Unknown or missing ledger operation")
    if not isinstance(ledger.get("rows"), list):
        raise ValueError("Ledger rows must be a list")
    catalog = source_catalog(bank)
    result = deepcopy(ledger)
    if result.get("completeness", "unknown") not in {"supported", "incomplete", "unknown"}:
        raise ValueError("Invalid completeness declaration")
    result.setdefault("completeness", "unknown")
    if not isinstance(result.get("conflicts", []), list):
        raise ValueError("Conflicts must be a list")
    result.setdefault("conflicts", [])
    expected = result.get("expected_status")
    if expected is not None:
        if (not isinstance(expected, list) or not expected
                or any(status not in STATUSES for status in expected)):
            raise ValueError("expected_status must list known statuses")
    for number, row in enumerate(result["rows"]):
        if not isinstance(row, dict):
            raise ValueError(f"Row {number} is not an object")
        if not isinstance(row.get("claim"), str) or not row["claim"].strip():
            raise ValueError(f"Row {number} has no claim")
        if row.get("status") not in STATUSES:
            raise ValueError(f"Row {number} has invalid status")
        if type(row.get("include")) is not bool or type(row.get("in_scope")) is not bool:
            raise ValueError(f"Row {number} requires explicit include and in_scope booleans")
        sources = row.get("source_ids")
        if (not isinstance(sources, list) or not sources
                or any(not isinstance(s, str) or s not in catalog for s in sources)):
            raise ValueError(f"Row {number} has missing or unknown source IDs")
        quotes = row.get("quotes")
        if not isinstance(quotes, list) or not quotes:
            raise ValueError(f"Row {number} needs verbatim source quotes")
        quoted = set()
        for quote in quotes:
            if not isinstance(quote, dict):
                raise ValueError(f"Row {number} has an invalid quote")
            source_id, text = quote.get("source_id"), quote.get("text")
            if source_id not in sources or not isinstance(text, str) or not text.strip():
                raise ValueError(f"Row {number} has an invalid quote source or text")
            if text not in catalog[source_id]["memory"]:
                raise ValueError(f"Row {number} quote is not verbatim in its source")
            quoted.add(source_id)
        if set(sources) != quoted:
            raise ValueError(f"Row {number} has a cited source without a quote")
        for key in ("entity_id", "event_id"):
            if key in row and row[key] is not None and not isinstance(row[key], str):
                raise ValueError(f"Row {number} {key} must be a string")
        if "value" in row and row["value"] is not None:
            _number(row["value"])
    result["structural_validation"] = {
        "status": "passed", "version": 1,
        "source_digest": _digest([[key, catalog[key]["memory"]] for key in sorted(catalog)]),
        "semantic_entailment_verified": False,
    }
    return result


def compute_ledger(ledger: dict) -> dict:
    """Compute only from declared complete, structurally validated records.

    ``supported`` means the structural calculation's prerequisites passed.  It
    is NOT proof of semantic completeness or grounding.  A separate verifier
    must approve the rows and scope before using the result in an answer.
    """
    def finish(supported: bool, value: Any = None, reason: str = "", rows=None, **extra):
        return {"supported": supported, "value": value, "reason": reason,
                "selected_rows": rows or [], "support_level": "structural_only", **extra}

    if (ledger.get("structural_validation") or {}).get("status") != "passed":
        return finish(False, reason="ledger_not_structurally_validated")
    if ledger.get("completeness") != "supported":
        return finish(False, reason="evidence_completeness_not_supported")
    conflicts = ledger.get("conflicts", [])
    if any(not isinstance(c, dict) or not (c.get("resolved") is True or c.get("status") == "resolved")
           for c in conflicts):
        return finish(False, reason="unresolved_conflicts")
    operation = ledger.get("operation")
    expected = ledger.get("expected_status")
    if operation in {"count", "sum"} and not expected:
        return finish(False, reason="expected_status_required_for_numeric_operations")
    rows = [row for row in ledger["rows"] if row["include"] and row["in_scope"]
            and (expected is None or row["status"] in expected)]
    if operation == "count":
        key = ledger.get("count_by")
        if key not in {"entity_id", "event_id"}:
            return finish(False, reason="count_by_must_be_entity_id_or_event_id")
        if any(not row.get(key) for row in rows):
            return finish(False, reason="missing_count_identity", rows=rows)
        return finish(True, len({row[key] for row in rows}), rows=rows)
    if operation == "sum":
        key = ledger.get("sum_by", "event_id")
        if key not in {"event_id", "entity_id"} or any(not row.get(key) for row in rows):
            return finish(False, reason="missing_sum_identity", rows=rows)
        amounts: dict[str, Decimal] = {}
        units = set()
        for row in rows:
            try:
                amount = _number(row.get("value"))
            except ValueError:
                return finish(False, reason="missing_or_invalid_amount", rows=rows)
            if row[key] in amounts and amounts[row[key]] != amount:
                return finish(False, reason="conflicting_amounts_for_same_identity", rows=rows)
            amounts[row[key]] = amount
            unit = row.get("unit")
            if unit is not None and not isinstance(unit, str):
                return finish(False, reason="invalid_unit", rows=rows)
            units.add(unit)
        if len(units) > 1:
            return finish(False, reason="mixed_or_missing_units", rows=rows)
        total = sum(amounts.values(), Decimal(0))
        value = int(total) if total == total.to_integral_value() else float(total)
        if isinstance(value, float) and not math.isfinite(value):
            return finish(False, reason="nonfinite_sum", rows=rows)
        return finish(True, value, rows=rows, unit=next(iter(units), None))
    if operation == "lookup":
        if not rows:
            return finish(False, reason="no_supported_lookup_rows")
        return finish(True, [row["claim"] for row in rows], rows=rows)
    if operation == "timeline":
        intervals = []
        for row in rows:
            event_time = row.get("event_time")
            if isinstance(event_time, str):
                event_time = {"start": event_time, "end": event_time}
            if not isinstance(event_time, dict):
                return finish(False, reason="missing_event_time", rows=rows)
            try:
                start = date.fromisoformat(event_time["start"])
                end = date.fromisoformat(event_time.get("end") or event_time["start"])
            except (ValueError, TypeError, KeyError):
                return finish(False, reason="invalid_event_time", rows=rows)
            if end < start:
                return finish(False, reason="reversed_event_interval", rows=rows)
            intervals.append((start, end, row))
        intervals.sort(key=lambda item: item[0])
        overlap = any(a[1] >= b[0] for a, b in zip(intervals, intervals[1:]))
        return finish(bool(rows), [row for _, _, row in intervals], rows=rows,
                      ordering="partial_interval_order" if overlap else "chronological")
    return finish(False, reason="unknown_operation")
