"""Extraction schema and structural source validation.

Exact quotes validate linkage, not semantic truth. In particular, this module
never infers that two facts supersede each other or that a candidate set is
complete. Source, entity, event, and fact identities are separate.
"""

from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation
from typing import Any, Literal
from urllib.parse import quote

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator

from .temporal import normalize_event_time, validate_report_date
from .temporal_ops import TemporalProgram, resolve_session_times


class ExtractionError(ValueError):
    """Invalid structured extraction; callers must retain raw sources and fail visibly."""


class _StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Evidence(_StrictModel):
    source_id: str = Field(min_length=1)
    quote: str = Field(min_length=1)


class Entity(_StrictModel):
    id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    kind: Literal["person", "organization", "place", "object", "other"]
    aliases: list[str]


class EventTime(_StrictModel):
    expression: str | None
    anchor: Literal["report_date", "unknown", "fact"]
    anchor_fact_id: str | None = None
    program: TemporalProgram | None = None

    @model_validator(mode="after")
    def check_anchor_and_expression(self):
        if self.expression is None and self.program is not None:
            raise ValueError("A temporal program requires an original source expression")
        if self.anchor == "fact":
            if not self.anchor_fact_id or self.program is None:
                raise ValueError("A fact anchor requires a local fact ID and a program")
            if self.program.kind not in {"shift", "period", "weekday", "offset_range", "order", "unknown"}:
                raise ValueError("This operation cannot use a fact anchor")
        elif self.anchor_fact_id is not None:
            raise ValueError("anchor_fact_id is only valid for a fact anchor")
        return self


class Quantity(_StrictModel):
    value: str = Field(pattern=r"^-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?$")
    unit: str = Field(min_length=1)

    @field_validator("value")
    @classmethod
    def finite_decimal(cls, value: str) -> str:
        try:
            number = Decimal(value)
        except InvalidOperation as exc:
            raise ValueError("quantity must be a finite decimal string") from exc
        if not number.is_finite():
            raise ValueError("quantity must be a finite decimal string")
        return value


class Link(_StrictModel):
    relation: Literal["corrects", "contradicts", "same_event", "supports", "causes"]
    target_fact_id: str = Field(min_length=1)
    evidence: list[Evidence] = Field(min_length=1)


class StatementQualifier(_StrictModel):
    """A sourced interpretation boundary, not an executable state transition."""

    kind: Literal["condition", "scope", "attribution"]
    text: str = Field(min_length=1)
    evidence: list[Evidence] = Field(min_length=1)

    @field_validator("text")
    @classmethod
    def nonblank_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("qualifier text must not be blank")
        return value


class Fact(_StrictModel):
    id: str = Field(min_length=1)
    text: str = Field(min_length=1)
    subject: str | None
    predicate: str = Field(min_length=1)
    object_text: str
    object_entity: str | None
    kind: Literal["state", "event", "preference", "instruction", "other"]
    status: Literal["completed", "ongoing", "planned", "cancelled", "uncertain", "reported"]
    negated: bool
    event_id: str | None
    event_time: EventTime
    quantity: Quantity | None
    evidence: list[Evidence] = Field(min_length=1)
    links: list[Link]
    # Missing annotations in older extraction payloads remain unknown. Existing
    # kind/status fields do not establish which speech act the source performed.
    speech_act: Literal[
        "assertion", "question", "request", "instruction", "recommendation", "preference", "unknown"
    ] = "unknown"
    qualifiers: list[StatementQualifier] = Field(default_factory=list)
    context_evidence: list[Evidence] = Field(default_factory=list)


class Summary(_StrictModel):
    text: str
    evidence: list[Evidence]


class SessionExtraction(_StrictModel):
    entities: list[Entity]
    facts: list[Fact]
    summary: Summary


def extraction_schema() -> dict[str, Any]:
    """Strict extraction schema; added annotations have backward-compatible defaults."""
    return SessionExtraction.model_json_schema()


def scoped_id(session_id: str, kind: str, local_id: str) -> str:
    """Collision-resistant textual namespaces, even when source IDs contain separators."""
    if not isinstance(session_id, str) or not session_id.strip():
        raise ValueError("session_id must be a nonempty string")
    if not isinstance(local_id, str) or not local_id.strip():
        raise ValueError("local_id must be a nonempty string")
    if kind not in {"turn", "fact", "entity", "event"}:
        raise ValueError("unsupported ID namespace")
    return f"{quote(session_id, safe='')}::{kind}:{quote(local_id, safe='')}"


def _content_text(message: dict[str, Any]) -> str:
    content = message.get("content", message.get("text", ""))
    if isinstance(content, list):
        parts = []
        for part in content:
            if not isinstance(part, dict) or part.get("type") != "text" or not isinstance(part.get("text"), str):
                raise ValueError("non-text content needs an explicit text caption before ingestion")
            parts.append(part["text"])
        content = "\n".join(parts)
    if not isinstance(content, str):
        raise ValueError("turn content must be text")
    captions: list[str] = []
    for name in ("caption", "image_caption", "img_caption", "blip_caption"):
        value = message.get(name)
        if value is not None:
            if not isinstance(value, str):
                raise ValueError(f"{name} must be supplied text")
            if value.strip() and value not in captions:
                captions.append(value)
    return content + "".join(f"\n[Provided image caption: {caption}]" for caption in captions)


def normalize_turns(messages: str | list[dict[str, Any]], session_id: str) -> list[dict[str, Any]]:
    """Keep source text, roles, speakers, IDs and supplied captions only.

    Evaluator fields (gold answers, has_answer, ability labels, future data and
    arbitrary metadata) do not enter the writer prompt through this boundary.
    """
    if isinstance(messages, str):
        messages = [{"role": "user", "content": messages}]
    if not isinstance(messages, list):
        raise ValueError("messages must be a string or a list of turn dictionaries")
    turns: list[dict[str, Any]] = []
    used: set[str] = set()
    for position, message in enumerate(messages):
        if not isinstance(message, dict):
            raise ValueError("each turn must be a dictionary")
        dia_id = message.get("dia_id", f"t{position}")
        if not isinstance(dia_id, str) or not dia_id.strip():
            raise ValueError("dia_id must be a nonempty string when supplied")
        if dia_id in used:
            raise ValueError("duplicate dia_id within a session")
        used.add(dia_id)
        role = message.get("role", "user")
        if role not in {"user", "assistant", "system", "tool"}:
            raise ValueError("turn role must be user, assistant, system, or tool")
        speaker = message.get("speaker") or role.title()
        if not isinstance(speaker, str) or not speaker.strip():
            raise ValueError("speaker must be a nonempty string")
        turns.append({
            "id": scoped_id(session_id, "turn", dia_id), "dia_id": dia_id,
            "role": role, "speaker": speaker, "content": _content_text(message),
            "position": position,
        })
    # Also validate the namespace on empty input.
    scoped_id(session_id, "turn", "validation")
    return turns


def _nonblank(value: str, label: str) -> None:
    if not value.strip():
        raise ExtractionError(f"{label} must not be blank")


def _source_evidence(evidence: list[dict[str, str]], source_by_id: dict[str, dict[str, Any]]) -> list[str]:
    source_ids: list[str] = []
    for item in evidence:
        source_id, span = item["source_id"], item["quote"]
        _nonblank(span, "evidence quote")
        if source_id not in source_by_id:
            raise ExtractionError("evidence references an unknown source ID")
        if span not in source_by_id[source_id]["content"]:
            raise ExtractionError("evidence quote is not an exact span of its cited source")
        if source_id not in source_ids:
            source_ids.append(source_id)
    return source_ids


def _has_literal_name(name: str, source_text: str) -> bool:
    return bool(re.search(r"(?<!\w)" + re.escape(name) + r"(?!\w)", source_text, flags=re.IGNORECASE))


def _check_correction_cycles(facts: list[dict[str, Any]]) -> None:
    graph = {fact["id"]: [link["target_fact_id"] for link in fact["links"] if link["relation"] == "corrects"] for fact in facts}
    # Iterative DFS avoids a recursion limit on long, explicit amendment chains.
    colors: dict[str, int] = {}
    for root in graph:
        if colors.get(root) == 2:
            continue
        stack = [(root, False)]
        while stack:
            node, finished = stack.pop()
            if finished:
                colors[node] = 2
                continue
            if colors.get(node) == 1:
                raise ExtractionError("correction links contain a cycle")
            if colors.get(node) == 2:
                continue
            colors[node] = 1
            stack.append((node, True))
            stack.extend((target, False) for target in reversed(graph[node]))


def validate_extraction(
    payload: dict[str, Any], turns: list[dict[str, Any]], session_id: str, reported_at: str | None
) -> dict[str, Any]:
    """Validate all-or-nothing, namespace IDs, and attach conservative times.

    No fact is silently dropped or given a fallback citation. Even a valid result
    may contain semantic mistakes; exact quotations are not a truth verifier.
    """
    report_date = validate_report_date(reported_at)
    try:
        extraction = SessionExtraction.model_validate(payload).model_dump()
    except ValidationError as exc:
        # Do not embed raw transcripts/model replies in an exception or log.
        locations = ", ".join(".".join(map(str, e["loc"])) for e in exc.errors(include_input=False)[:8])
        raise ExtractionError(f"extraction schema validation failed at: {locations}") from None
    source_by_id = {turn["id"]: turn for turn in turns}
    if len(source_by_id) != len(turns):
        raise ExtractionError("source turn IDs are not unique")
    for turn in turns:
        if turn["id"] != scoped_id(session_id, "turn", turn["dia_id"]):
            raise ExtractionError("source turn ID belongs to a different session namespace")
    source_text = "\n".join(turn["speaker"] + "\n" + turn["content"] for turn in turns)
    entities: dict[str, dict[str, Any]] = {}
    for entity in extraction["entities"]:
        _nonblank(entity["id"], "entity ID")
        _nonblank(entity["name"], "entity name")
        if entity["id"] in entities:
            raise ExtractionError("duplicate entity ID")
        for alias in entity["aliases"]:
            _nonblank(alias, "entity alias")
            if not _has_literal_name(alias, source_text):
                raise ExtractionError("entity alias is not present in the source text or speakers")
        if not _has_literal_name(entity["name"], source_text) and not entity["aliases"]:
            raise ExtractionError("entity name requires a literal source name or alias")
        entities[entity["id"]] = entity

    local_facts: dict[str, dict[str, Any]] = {}
    warnings: list[str] = []
    for fact in extraction["facts"]:
        _nonblank(fact["id"], "fact ID")
        _nonblank(fact["text"], "fact text")
        _nonblank(fact["predicate"], "fact predicate")
        if fact["id"] in local_facts:
            raise ExtractionError("duplicate fact ID")
        for key in ("subject", "object_entity"):
            if fact[key] is not None and fact[key] not in entities:
                raise ExtractionError(f"fact {key} references an unknown entity")
        if fact["event_id"] is not None:
            _nonblank(fact["event_id"], "event ID")
        if fact["quantity"] is not None:
            _nonblank(fact["quantity"]["unit"], "quantity unit")
        fact["source_ids"] = _source_evidence(fact["evidence"], source_by_id)
        # Main assertion evidence and interpretive context have different roles.
        # Keep them separate so retrieving an antecedent does not make its speaker
        # the reporter of this claim. Retrieval must recover both sets of turns.
        context_source_ids: list[str] = []
        for qualifier in fact["qualifiers"]:
            qualifier["source_ids"] = _source_evidence(qualifier["evidence"], source_by_id)
            context_source_ids.extend(qualifier["source_ids"])
        context_source_ids.extend(_source_evidence(fact["context_evidence"], source_by_id))
        fact["context_source_ids"] = list(dict.fromkeys(context_source_ids))
        fact["reporters"] = [
            {"source_id": source_id, "speaker": source_by_id[source_id]["speaker"],
             "role": source_by_id[source_id]["role"]}
            for source_id in fact["source_ids"]
        ]
        expression = fact["event_time"]["expression"]
        if expression is not None:
            _nonblank(expression, "event time expression")
            # An accepted proposal can obtain its date from an antecedent.
            # Keep that source as context instead of making its speaker the
            # reporter of the later acceptance. Both lists were quote-checked.
            time_evidence = fact["evidence"] + fact["context_evidence"]
            if not any(expression in evidence["quote"] for evidence in time_evidence):
                raise ExtractionError("event time expression is not a literal span of fact or context evidence")
        fact["reported_at"] = report_date
        fact["subject_name"] = entities[fact["subject"]]["name"] if fact["subject"] is not None else None
        fact["object_name"] = entities[fact["object_entity"]]["name"] if fact["object_entity"] is not None else None
        local_facts[fact["id"]] = fact

    for fact in extraction["facts"]:
        for link in fact["links"]:
            if link["target_fact_id"] not in local_facts:
                raise ExtractionError("link references an unknown fact ID")
            if link["target_fact_id"] == fact["id"]:
                raise ExtractionError("self-referential fact links are not supported")
            link["source_ids"] = _source_evidence(link["evidence"], source_by_id)
    _check_correction_cycles(extraction["facts"])

    # Resolve only after all local facts and their source evidence have been checked.
    resolved_times = resolve_session_times(extraction["facts"], report_date, normalize_event_time)
    for fact in extraction["facts"]:
        time = resolved_times[fact["id"]]
        fact["event_time"] = time
        if time.get("anchor_fact_id"):
            time["anchor_fact_id"] = scoped_id(session_id, "fact", time["anchor_fact_id"])
        if time["ambiguous"]:
            warnings.append(f"Unresolved or ambiguous event time for {scoped_id(session_id, 'fact', fact['id'])}.")
        if time.get("expression") and time.get("resolution_method") == "legacy_parser":
            warnings.append("A temporal expression had no typed program; legacy parsing used.")

    summary = extraction["summary"]
    if summary["text"].strip() and not summary["evidence"]:
        raise ExtractionError("nonempty summary needs source evidence")
    summary["source_ids"] = _source_evidence(summary["evidence"], source_by_id)
    for entity in extraction["entities"]:
        entity["id"] = scoped_id(session_id, "entity", entity["id"])
    for fact in extraction["facts"]:
        fact["id"] = scoped_id(session_id, "fact", fact["id"])
        for key in ("subject", "object_entity"):
            if fact[key] is not None:
                fact[key] = scoped_id(session_id, "entity", fact[key])
        if fact["event_id"] is not None:
            fact["event_id"] = scoped_id(session_id, "event", fact["event_id"])
        for link in fact["links"]:
            link["target_fact_id"] = scoped_id(session_id, "fact", link["target_fact_id"])
    if not extraction["facts"]:
        warnings.append("No atomic facts extracted; raw source turns remain available.")
    return {**extraction, "warnings": warnings}
