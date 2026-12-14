"""Query-independent memory construction with lossless source retention.

The writer creates new memory banks; it is not a reproduction of the historical
mnemo extractor.  Every original turn and supplied caption is retained.  Facts
are linked by exact quotations, which establishes provenance but does not prove
semantic entailment.  Extraction failures remain explicit and leave source-only
memory usable.  No inferred supersession is applied to existing claims.
"""
from __future__ import annotations

from copy import deepcopy
import hashlib
import json
import re
from typing import Any

from . import prompts
from .semantics import STATUSES
from .transport import parse_json


def _sha(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def _id(kind: str, bank_key: str, session_id: str, local_id: str) -> str:
    return kind + "_" + _sha([bank_key, session_id, local_id, kind])[:24]


def _prepare_histories(document: dict) -> list[dict]:
    """Validate the complete source document before making any model call."""
    if not isinstance(document, dict) or not isinstance(document.get("histories"), list):
        raise ValueError("sessions_doc must contain a histories list")
    histories, seen_banks = [], set()
    for history in document["histories"]:
        if not isinstance(history, dict):
            raise ValueError("Every history must be an object")
        key = history.get("bank_key")
        group = history.get("group_id")
        if (not isinstance(key, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,199}", key)
                or key in seen_banks):
            raise ValueError("Each history requires a unique bank_key usable as a safe filename stem")
        if not isinstance(group, str) or not group.strip():
            raise ValueError("Each history requires a nonempty group_id")
        if not isinstance(history.get("sessions"), list):
            raise ValueError("History sessions must be a list")
        seen_banks.add(key)
        sessions, seen_sessions = [], set()
        for session in history["sessions"]:
            if not isinstance(session, dict):
                raise ValueError("Every session must be an object")
            session_id = session.get("session_id")
            if (not isinstance(session_id, str) or not session_id.strip()
                    or session_id in seen_sessions):
                raise ValueError("Session IDs must be nonempty and unique within their history")
            session_date = session.get("date")
            if session_date is not None and not isinstance(session_date, str):
                raise ValueError("A source session date must be a string or null")
            if not isinstance(session.get("turns"), list):
                raise ValueError("Session turns must be a list")
            seen_sessions.add(session_id)
            turns, seen_turns = [], set()
            for turn in session["turns"]:
                if not isinstance(turn, dict):
                    raise ValueError("Every turn must be an object")
                turn_id = turn.get("id")
                if not isinstance(turn_id, str) or not turn_id.strip() or turn_id in seen_turns:
                    raise ValueError("Turn IDs must be nonempty and unique within their session")
                if not isinstance(turn.get("text"), str):
                    raise ValueError("Every original turn must contain string text")
                for field in ("speaker", "role", "caption"):
                    if turn.get(field) is not None and not isinstance(turn[field], str):
                        raise ValueError(f"Turn {field} must be a string or null")
                seen_turns.add(turn_id)
                # Whitelisting prevents benchmark questions, gold, and ability
                # labels from accidentally entering the extractor payload.
                turns.append({field: turn.get(field) for field in
                              ("id", "speaker", "role", "text", "caption")})
            sessions.append({"session_id": session_id, "date": session_date, "turns": turns})
        histories.append({"bank_key": key, "group_id": group, "sessions": sessions})
    return histories


def _source_items(bank_key: str, session: dict) -> list[dict]:
    items = []
    for turn_index, turn in enumerate(session["turns"]):
        speaker = turn.get("speaker") or turn.get("role") or "unspecified"
        metadata = {
            "type": "turn", "subtype": "turn_raw", "session": session["session_id"],
            "session_date": session["date"], "speaker": speaker, "role": turn.get("role"),
            "turn_idx": turn_index, "dia_id": turn["id"], "source_kind": "original_turn",
            "source_refs": [{"bank_key": bank_key, "session_id": session["session_id"],
                             "turn_id": turn["id"], "field": "text"}],
        }
        items.append({"id": _id("turn", bank_key, session["session_id"], turn["id"]),
                      "memory": turn["text"], "metadata": metadata})
        caption = turn.get("caption")
        if caption is not None and caption != "":
            caption_metadata = deepcopy(metadata)
            caption_metadata.update(type="caption", subtype="caption_raw",
                                    source_kind="supplied_image_caption",
                                    source_owner=speaker, speaker="supplied_image_caption")
            caption_metadata["source_refs"][0]["field"] = "caption"
            items.append({"id": _id("caption", bank_key, session["session_id"], turn["id"]),
                          "memory": caption, "metadata": caption_metadata})
    return items


def _validate_extraction(data: Any, sources: list[dict]) -> tuple[list[dict], str]:
    if not isinstance(data, dict) or not isinstance(data.get("facts"), list):
        raise ValueError("Extractor must return a facts list")
    summary = data.get("summary", "")
    if not isinstance(summary, str):
        raise ValueError("Extractor summary must be a string")
    catalog = {source["id"]: source for source in sources}
    facts = []
    for position, fact in enumerate(data["facts"]):
        if not isinstance(fact, dict) or not isinstance(fact.get("text"), str) or not fact["text"].strip():
            raise ValueError(f"Fact {position} needs nonempty text")
        source_ids = fact.get("source_ids")
        if (not isinstance(source_ids, list) or not source_ids
                or any(not isinstance(identifier, str) or identifier not in catalog
                       for identifier in source_ids)):
            raise ValueError(f"Fact {position} has a missing or unknown source")
        quotes = fact.get("quotes")
        if not isinstance(quotes, list) or not quotes:
            raise ValueError(f"Fact {position} needs source quotations")
        quoted = set()
        for quote in quotes:
            if not isinstance(quote, dict):
                raise ValueError(f"Fact {position} has an invalid quote")
            source_id, text = quote.get("source_id"), quote.get("text")
            if (source_id not in source_ids or not isinstance(text, str) or not text.strip()
                    or text not in catalog[source_id]["memory"]):
                raise ValueError(f"Fact {position} quote is not a verbatim source span")
            quoted.add(source_id)
        if quoted != set(source_ids):
            raise ValueError(f"Fact {position} has an unquoted citation")
        if fact.get("status") is not None and fact["status"] not in STATUSES:
            raise ValueError(f"Fact {position} has an unsupported status")
        facts.append(deepcopy(fact))
    return facts, summary


def build_memory(sessions_doc: dict, client=None) -> dict:
    """Build banks from source histories with an OpenAI-compatible chat client.

    Input: {histories:[{bank_key,group_id,sessions:[{session_id,date,
    turns:[{id,speaker,role,text,caption?}]}]}]}. No gold labels are model inputs.

    With client=None, mode='raw' retains sources without making extraction calls;
    extraction_complete is null because extraction was not requested.
    Invalid source schemas raise before API calls. Invalid extraction is recorded
    per session; all its original source items remain. A session's derived facts
    are accepted atomically only after every fact passes structural validation.
    """
    histories = _prepare_histories(sessions_doc)
    banks = {}
    reports = {
        "schema_version": 1, "implementation": "source-preserving-writer-v1",
        "mode": "raw" if client is None else "extract",
        "extraction_requested": client is not None,
        "prompt_sha256": hashlib.sha256(prompts.EXTRACT_SYSTEM.encode()).hexdigest(),
        "histories": {}, "extraction_failures": [],
        "extraction_complete": None if client is None else True, "source_bank_usable": True,
        "semantic_entailment_verified": False,
    }
    for history in histories:
        key = history["bank_key"]
        bank = []
        report = {"group_id": history["group_id"], "sessions": [],
                  "source_items": 0, "fact_items": 0, "summary_items": 0,
                  "extraction_failures": 0,
                  "extraction_complete": None if client is None else True,
                  "source_bank_usable": True, "source_sha256": _sha(history)}
        for session in history["sessions"]:
            sources = _source_items(key, session)
            bank.extend(sources)
            report["source_items"] += len(sources)
            payload = [{"id": source["id"], "text": source["memory"],
                        "speaker": source["metadata"]["speaker"],
                        "session": source["metadata"]["session"],
                        "date": source["metadata"]["session_date"]} for source in sources]
            session_report = {"session_id": session["session_id"],
                              "source_item_ids": [source["id"] for source in sources],
                              "input_sha256": _sha(payload), "status": "pending",
                              "facts": 0, "summary_added": False}
            if client is None:
                session_report["status"] = "source_only_requested"
                report["sessions"].append(session_report)
                continue
            try:
                response = client.chat([
                    {"role": "system", "content": prompts.EXTRACT_SYSTEM},
                    {"role": "user", "content": json.dumps({"sources": payload}, ensure_ascii=False)},
                ], response_json=True)
                if not isinstance(response, dict):
                    raise ValueError("Extractor response is not an object")
                session_report["extraction_response"] = {
                    field: deepcopy(response.get(field)) for field in
                    ("model", "finish_reason", "usage", "content")}
                if response.get("finish_reason") not in {"stop", "eos_token"}:
                    raise ValueError("Extractor did not report complete generation")
                extracted = parse_json(response.get("content"))
                facts, summary = _validate_extraction(extracted, sources)
                additions = []
                for index, fact in enumerate(facts):
                    fields = {k: deepcopy(v) for k, v in fact.items()
                              if k not in {"text", "source_ids", "quotes", "supersedes"}}
                    metadata = {
                        "type": "observation", "subtype": "atomic_fact",
                        "session": session["session_id"], "session_date": session["date"],
                        "speaker": fact.get("source_speaker"),
                        "source_item_ids": list(dict.fromkeys(fact["source_ids"])),
                        "quotes": deepcopy(fact["quotes"]), "claim_fields": fields,
                        "grounding_status": "quote_linked_semantics_unverified",
                        "source_refs": [deepcopy(source["metadata"]["source_refs"][0])
                                        for source in sources if source["id"] in fact["source_ids"]],
                        "supersession_applied": False,
                    }
                    for field in ("subject", "source_speaker", "fact_type", "status", "entity_id",
                                  "event_id", "property", "object", "event_time", "uncertainty"):
                        if field in fact:
                            metadata[field] = deepcopy(fact[field])
                    if fact.get("supersedes"):
                        metadata["unverified_supersedes"] = deepcopy(fact["supersedes"])
                    additions.append({"id": _id("fact", key, session["session_id"], str(index)),
                                      "memory": fact["text"], "metadata": metadata})
                if summary.strip():
                    additions.append({
                        "id": _id("summary", key, session["session_id"], "summary"),
                        "memory": summary,
                        "metadata": {"type": "summary", "subtype": "session_summary",
                                     "session": session["session_id"], "session_date": session["date"],
                                     "source_item_ids": [source["id"] for source in sources],
                                     "grounding_status": "unverified_derived_summary",
                                     "speaker": "derived_summary", "source_refs": [
                                         deepcopy(source["metadata"]["source_refs"][0]) for source in sources]},
                    })
                bank.extend(additions)
                report["fact_items"] += len(facts)
                report["summary_items"] += int(bool(summary.strip()))
                session_report.update(status="extracted", facts=len(facts),
                                      summary_added=bool(summary.strip()))
            except Exception as error:
                # Avoid logging response bodies or transport credentials in an
                # exception string. Complete model output is already a separate
                # explicitly private trace when a response was received.
                failure = {"bank_key": key, "session_id": session["session_id"],
                           "error_type": type(error).__name__,
                           "status": "source_only_after_extraction_failure"}
                reports["extraction_failures"].append(failure)
                reports["extraction_complete"] = False
                report["extraction_failures"] += 1
                report["extraction_complete"] = False
                session_report.update(status=failure["status"], error_type=failure["error_type"])
            report["sessions"].append(session_report)
        if len({item["id"] for item in bank}) != len(bank):
            raise ValueError("Internal source/claim occurrence ID collision")
        banks[key] = bank
        reports["histories"][key] = report
    reports["totals"] = {"histories": len(banks),
                         "source_items": sum(r["source_items"] for r in reports["histories"].values()),
                         "fact_items": sum(r["fact_items"] for r in reports["histories"].values()),
                         "summary_items": sum(r["summary_items"] for r in reports["histories"].values()),
                         "extraction_failures": len(reports["extraction_failures"])}
    return {"banks": banks, "reports": reports}
