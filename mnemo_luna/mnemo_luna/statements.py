"""Source dependencies of extracted statement semantics, without state inference."""
from __future__ import annotations

from typing import Any


def context_source_ids(fact: dict[str, Any]) -> list[str]:
    """Read both normalized IDs and original quotes; never infer an antecedent.

    Main assertion evidence stays separate so an assistant who supplies a
    referent does not become the reporter of a later user's decision.
    """
    ids = list(fact.get("context_source_ids", []))
    ids.extend(entry["source_id"] for entry in fact.get("context_evidence", []))
    for qualifier in fact.get("qualifiers", []):
        ids.extend(qualifier.get("source_ids", []))
        ids.extend(entry["source_id"] for entry in qualifier.get("evidence", []))
    return list(dict.fromkeys(ids))


def validate_statement_sources(fact: dict[str, Any], sources: dict[str, dict]) -> None:
    """Fail rather than render a qualified claim without its context sources."""
    if not set(context_source_ids(fact)).issubset(sources):
        raise ValueError("Statement has missing context or qualifier source dialogue")
    quotes = list(fact.get("context_evidence", []))
    for qualifier in fact.get("qualifiers", []):
        quotes.extend(qualifier.get("evidence", []))
    for entry in quotes:
        sid, quote = entry["source_id"], entry["quote"]
        if sid not in sources or not quote.strip() or quote not in sources[sid]["content"]:
            raise ValueError("Statement context quote does not match the supplied source")
