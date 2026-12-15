"""Paired annotation evaluation with frozen evidence and separate grading labels.

This runner compares presentation of the same new memories. It does not compare
old/new writers, add a production judge, or certify a benchmark improvement.
"""

from __future__ import annotations

from copy import deepcopy
from dataclasses import asdict, replace
from datetime import datetime, timezone
import inspect
import json
import os
from pathlib import Path
import statistics
from typing import Any
from urllib.parse import urlsplit, urlunsplit
from uuid import uuid4

from .config import Config
from .memory import Memory
from . import prompts
from .schema import extraction_schema, normalize_turns
from .temporal import validate_report_date
from .transport import digest

ARMS = ("control", "statement_annotations")


def _object(value, allowed, required, where):
    if not isinstance(value, dict) or set(value) - set(allowed) or set(required) - set(value):
        raise ValueError(f"Invalid fields at {where}")
    return value


def _string(value, where):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{where} must be nonblank text")
    return value


def _list(value, where, *, nonempty=True):
    if not isinstance(value, list) or (nonempty and not value):
        raise ValueError(f"{where} must be {'a nonempty' if nonempty else 'a'} list")
    return value


def validate_panel(panel: dict[str, Any]) -> dict[str, Any]:
    """Return a normalized, strict panel without a model, credential, or disk call.

    Evaluation labels remain under question.evaluation for offline export only.
    Runtime calls receive explicitly selected conversation/question fields.
    """
    _object(panel, {"schema_version", "name", "split", "histories", "questions"},
            {"schema_version", "name", "split", "histories", "questions"}, "panel")
    if type(panel["schema_version"]) is not int or panel["schema_version"] != 1:
        raise ValueError("Only panel schema_version 1 is supported")
    normalized = {"schema_version": 1, "name": _string(panel["name"], "name"),
                  "split": _string(panel["split"], "split"), "histories": [], "questions": []}
    users: set[str] = set()
    turn_fields = {"role", "speaker", "content", "text", "dia_id", "caption", "image_caption", "img_caption", "blip_caption"}
    for history in _list(panel["histories"], "histories"):
        _object(history, {"user_id", "sessions"}, {"user_id", "sessions"}, "history")
        user = _string(history["user_id"], "user_id")
        if user in users:
            raise ValueError("Duplicate history user_id")
        users.add(user)
        result = {"user_id": user, "sessions": []}
        session_ids: set[str] = set()
        for session in _list(history["sessions"], "sessions"):
            _object(session, {"session_id", "reported_at", "messages"}, {"session_id", "messages"}, "session")
            sid = _string(session["session_id"], "session_id")
            if sid in session_ids:
                raise ValueError("Duplicate session_id within history")
            session_ids.add(sid)
            reported_at = validate_report_date(session.get("reported_at"))
            messages = _list(session["messages"], "messages")
            for message in messages:
                _object(message, turn_fields, set(), "message")
                if ("content" in message) == ("text" in message):
                    raise ValueError("Each message needs exactly one of content or text")
            turns = normalize_turns(messages, sid)
            if not any(turn["content"].strip() for turn in turns):
                raise ValueError("A session must contain nonempty source text")
            # Captions are now inside content. They must not be appended twice.
            result["sessions"].append({"session_id": sid, "reported_at": reported_at,
                "messages": [{key: turn[key] for key in ("role", "speaker", "content", "dia_id")} for turn in turns]})
        normalized["histories"].append(result)
    qids: set[str] = set()
    for question in _list(panel["questions"], "questions"):
        _object(question, {"qid", "user_id", "question", "as_of", "evaluation"},
                {"qid", "user_id", "question"}, "question")
        qid = _string(question["qid"], "qid")
        if qid in qids:
            raise ValueError("Duplicate qid")
        qids.add(qid)
        user = _string(question["user_id"], "question.user_id")
        if user not in users:
            raise ValueError("Question references an unknown history")
        row = {"qid": qid, "user_id": user,
               "question": _string(question["question"], "question.question"),
               "as_of": validate_report_date(question.get("as_of"))}
        evaluation = question.get("evaluation", {})
        _object(evaluation, {"gold", "rubric"}, set(), "evaluation")
        labels: dict[str, Any] = {}
        if "gold" in evaluation:
            labels["gold"] = _string(evaluation["gold"], "evaluation.gold")
        if "rubric" in evaluation:
            criteria, criterion_ids = [], set()
            for criterion in _list(evaluation["rubric"], "evaluation.rubric"):
                _object(criterion, {"id", "text"}, {"id", "text"}, "rubric criterion")
                cid = _string(criterion["id"], "criterion.id")
                if cid in criterion_ids:
                    raise ValueError("Duplicate rubric criterion ID")
                criterion_ids.add(cid)
                criteria.append({"id": cid, "text": _string(criterion["text"], "criterion.text")})
            labels["rubric"] = criteria
        row["evaluation"] = labels
        normalized["questions"].append(row)
    return normalized


def _model_identity(model):
    identity = deepcopy(model.identity())
    # ModelConfig.identity already omits key-file paths and key environment names.
    # Also avoid persisting credentials or query tokens embedded in a custom URL.
    url = urlsplit(identity["base_url"])
    host = url.hostname or ""
    if ":" in host:
        host = f"[{host}]"
    if url.port is not None:
        host += f":{url.port}"
    identity["base_url"] = urlunsplit((url.scheme, host, url.path, "", ""))
    # Free provider options are represented by a hash instead of arbitrary strings.
    if "provider" in identity["request_options"]:
        identity["request_options"]["provider"] = {
            "configuration_sha256": digest(identity["request_options"]["provider"])}
    return identity


def _public_config(config):
    return {"extractor": _model_identity(config.extractor),
            "distiller": _model_identity(config.distiller), "reader": _model_identity(config.reader),
            "embeddings": {**_model_identity(config.embeddings),
                           "enabled": config.embeddings.enabled, "batch_size": config.embeddings.batch_size},
            "retrieval": asdict(config.retrieval), "pipeline": asdict(config.pipeline)}


def comparison_plan(config: Config | dict, panel: dict, *, repeats: int = 3,
                    distill: bool = False) -> dict[str, Any]:
    """Validate inputs and describe the paired run, without credentials or network."""
    if type(repeats) is not int or repeats < 1:
        raise ValueError("repeats must be a positive integer")
    if type(distill) is not bool:
        raise ValueError("distill must be a boolean")
    config = config if isinstance(config, Config) else Config.from_dict(config)
    panel = validate_panel(panel)
    inference_panel = deepcopy(panel)
    for question in inference_panel["questions"]:
        del question["evaluation"]
    config_identity = _public_config(config)
    if config.pipeline.compiler:
        raise ValueError("Compiler reuses annotations. Disable it for the statement rendering ablation.")
    from .recovery import span_schema
    plan = {"schema_version": 1, "run_id": uuid4().hex,
            "name": panel["name"], "split": panel["split"],
            "panel_sha256": digest(panel), "inference_panel_sha256": digest(inference_panel),
            "config": config_identity, "config_sha256": digest(config_identity),
            "extraction_schema_sha256": digest(span_schema() if config.pipeline.span_sources else extraction_schema()),
            "prompt_version": prompts.SPAN_VERSION if config.pipeline.span_sources else prompts.PROMPT_VERSION,
            "prompt_module_sha256": digest(inspect.getsource(prompts)),
            "histories": len(panel["histories"]),
            "sessions": sum(len(history["sessions"]) for history in panel["histories"]),
            "questions": len(panel["questions"]), "repeats": repeats, "distill": distill,
            "arms": {"control": {"statement_annotations": False},
                     "statement_annotations": {"statement_annotations": True}},
            "planned_answer_rows": len(panel["questions"]) * repeats * len(ARMS),
            "comparison": "same extracted records and same retrieved bundle; annotation rendering only",
            "counterbalance": "SHA256(qid) parity plus repeat; repeat is zero-based",
            "judge_calls": 0, "accuracy_verified": False,
            "generation_calls_per_answer_attempt": 2 if distill else 1,
            "extraction_calls_per_session": 1,
            "empty_evidence_behavior": "deterministic abstention without generation",
            "no_automatic_retries": True,
            "artifacts_are_private": True}
    plan["expected_rows"] = [
        {"row_id": _row_id(plan, question, repeat, arm), "qid": question["qid"],
         "repeat": repeat, "arm": arm,
         "rubric_criterion_ids": [criterion["id"] for criterion in question["evaluation"].get("rubric", [])]}
        for question in panel["questions"] for repeat in range(repeats) for arm in ARMS
    ]
    return plan


def _write_json(path: Path, value):
    with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w", encoding="utf-8") as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2, allow_nan=False)
        handle.write("\n")


def _append(path: Path, value):
    with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600), "a", encoding="utf-8") as handle:
        handle.write(json.dumps(value, ensure_ascii=False, allow_nan=False) + "\n")


def _positions(memory):
    return len(memory.client.receipts), len(getattr(memory.embedder, "receipts", []))


def _receipts(memory, position):
    return deepcopy(memory.client.receipts[position[0]:] +
                    getattr(memory.embedder, "receipts", [])[position[1]:])


def _count(receipts, embedding=False):
    return sum(receipt.get("http_requests", 0) for receipt in receipts
               if (receipt.get("stage") == "embed") == embedding)


def _annotation_counts(facts):
    """Presence is observable; it is not a semantic-quality grade."""
    return {"facts": len(facts),
            "known_speech_acts": sum(f.get("speech_act", "unknown") != "unknown" for f in facts),
            "qualifiers": sum(len(f.get("qualifiers", [])) for f in facts),
            "facts_with_context_evidence": sum(bool(f.get("context_evidence")) for f in facts)}


def _row_id(plan, question, repeat, arm):
    return digest({"run_id": plan["run_id"], "panel_sha256": plan["panel_sha256"],
                   "config_sha256": plan["config_sha256"],
                   "prompt_module_sha256": plan["prompt_module_sha256"],
                   "extraction_schema_sha256": plan["extraction_schema_sha256"], "qid": question["qid"],
                   "repeat": repeat, "arm": arm, "distill": plan["distill"]})


def _arm_order(qid, repeat):
    parity = (int(digest(qid)[:8], 16) + repeat) % 2
    return ARMS if parity == 0 else tuple(reversed(ARMS))


def run_comparison(config: Config | dict, panel: dict, out_dir: str | Path, *,
                   repeats: int = 3, distill: bool = False, client=None, embedder=None) -> dict[str, Any]:
    """Run one writer and paired readers; grade later with an independent protocol.

    Each question retrieves exactly once. Both arms and every repeat receive the
    same bundle. Failure rows are retained, and degraded raw-only extraction is
    labeled. A fresh output directory and isolated database prevent cache mixing.
    """
    normalized = validate_panel(panel)
    config = config if isinstance(config, Config) else Config.from_dict(config)
    plan = comparison_plan(config, normalized, repeats=repeats, distill=distill)
    destination = Path(out_dir)
    destination.mkdir(parents=True, mode=0o700, exist_ok=False)
    plan["created_at_utc"] = datetime.now(timezone.utc).isoformat()
    _write_json(destination / "manifest.json", plan)
    # Gold and rubric text are never passed to Memory or a model invocation.
    _write_json(destination / "evaluation.json", {
        "schema_version": 1, "panel_sha256": plan["panel_sha256"],
        "questions": [{"qid": q["qid"], "question": q["question"], **q["evaluation"]}
                      for q in normalized["questions"]]})
    runtime = replace(config, storage=replace(config.storage, path=str(destination / "memory.sqlite3")))
    answer_rows, all_receipts, extraction_failures, grade_rows = [], [], [], []
    with Memory(runtime, client=client, embedder=embedder) as memory:
        for history in normalized["histories"]:
            for session in history["sessions"]:
                position = _positions(memory)
                extraction = {"user_id": history["user_id"], "session_id": session["session_id"],
                              "reported_at": session["reported_at"], "status": "ok"}
                try:
                    result = memory.add(session["messages"], history["user_id"],
                                        session_date=session["reported_at"], session_id=session["session_id"])
                    extraction["facts"] = result["facts"]
                    extraction["warnings"] = result.get("warnings", [])
                    stored = next(s for s in memory.store.sessions(history["user_id"])
                                  if s["session_id"] == session["session_id"])
                    extraction["annotation_presence"] = _annotation_counts(stored.get("facts", []))
                    if result.get("status") in {"partial", "raw"}:
                        extraction["status"] = result["status"]
                        extraction_failures.append({"user_id": history["user_id"],
                            "session_id": session["session_id"], "reported_at": session["reported_at"],
                            "error_type": result["status"]})
                except Exception as exc:
                    extraction.update(status="failed", error_type=type(exc).__name__)
                    extraction_failures.append({key: extraction[key] for key in (
                        "user_id", "session_id", "reported_at", "error_type")})
                receipts = _receipts(memory, position)
                extraction["receipts"] = receipts
                all_receipts.extend(receipts)
                _append(destination / "extraction.jsonl", extraction)

        for question in normalized["questions"]:
            position = _positions(memory)
            bundle, retrieval_error = None, None
            try:
                bundle = memory.search(question["question"], question["user_id"], as_of=question["as_of"])
            except Exception as exc:
                retrieval_error = type(exc).__name__
            retrieval_receipts = _receipts(memory, position)
            all_receipts.extend(retrieval_receipts)
            evidence_hash = digest(bundle) if bundle is not None else None
            cutoff = question["as_of"]
            eligible_failures = [f for f in extraction_failures if f["user_id"] == question["user_id"]
                                 and (cutoff is None or (f["reported_at"] is not None and f["reported_at"] <= cutoff))]
            failed_sids = {failure["session_id"] for failure in eligible_failures
                           if failure["error_type"] != "partial"}
            raw_fallback = bool(bundle and any(source["session_id"] in failed_sids for source in bundle["sources"]))
            _append(destination / "evidence.jsonl", {
                "qid": question["qid"], "evidence_sha256": evidence_hash, "bundle": bundle,
                "annotation_presence": _annotation_counts(bundle["facts"]) if bundle is not None else None,
                "retrieval_error_type": retrieval_error, "receipts": retrieval_receipts})
            for repeat in range(repeats):
                for order_index, arm in enumerate(_arm_order(question["qid"], repeat)):
                    row = {"row_id": _row_id(plan, question, repeat, arm), "run_id": plan["run_id"],
                           "qid": question["qid"],
                           "user_id": question["user_id"], "repeat": repeat, "arm": arm,
                           "order_index": order_index, "statement_annotations": arm == ARMS[1],
                           "distill": distill, "evidence_sha256": evidence_hash,
                           "status": "ok", "answer": None,
                           "degraded_extraction": bool(eligible_failures),
                           "extraction_failures": deepcopy(eligible_failures), "raw_fallback_used": raw_fallback,
                           "rubric_criterion_ids": [c["id"] for c in question["evaluation"].get("rubric", [])]}
                    position = _positions(memory)
                    if retrieval_error:
                        row.update(status="failed", error_stage="retrieval", error_type=retrieval_error)
                    else:
                        try:
                            # No evaluation object or full panel crosses this boundary.
                            result = memory.answer_bundle(question["question"], deepcopy(bundle),
                                question["user_id"], distill=distill, statement_annotations=arm == ARMS[1])
                            row["answer"] = result["answer"]
                            row["result"] = result
                        except Exception as exc:
                            row.update(status="failed", error_stage="answer", error_type=type(exc).__name__)
                    receipts = _receipts(memory, position)
                    row["receipts"] = receipts
                    row["generation_requests"] = _count(receipts)
                    row["embedding_requests"] = _count(receipts, embedding=True)
                    row["output_sha256"] = digest({"answer": row["answer"], "status": row["status"]})
                    all_receipts.extend(receipts)
                    answer_rows.append(row)
                    _append(destination / "answers.jsonl", row)
                    grade_rows.append({key: row[key] for key in (
                        "row_id", "qid", "repeat", "arm", "output_sha256")})
    database = destination / "memory.sqlite3"
    if database.exists():
        database.chmod(0o600)
    _write_json(destination / "grades.template.json", {
        "schema_version": 1,
        "protocol": {"id": "REPLACE_WITH_FROZEN_PROTOCOL_ID", "kind": "binary",
                     "model": "REPLACE_WITH_INDEPENDENT_JUDGE", "prompt_sha256": "REPLACE_WITH_PROMPT_SHA256"},
        "rows": [{**row, "label": None} for row in grade_rows]})
    summary = {"schema_version": 1, "panel_sha256": plan["panel_sha256"],
               "planned_answer_rows": plan["planned_answer_rows"], "answer_rows": len(answer_rows),
               "successful_answer_rows": sum(row["status"] == "ok" for row in answer_rows),
               "failed_answer_rows": sum(row["status"] != "ok" for row in answer_rows),
               "extraction_failures": len(extraction_failures),
               "degraded_answer_rows": sum(row["degraded_extraction"] for row in answer_rows),
               "raw_fallback_rows": sum(row["raw_fallback_used"] for row in answer_rows),
               "generation_requests": _count(all_receipts),
               "embedding_requests": _count(all_receipts, embedding=True),
               "judge_requests": 0, "accuracy_verified": False,
               "qualification": "ungraded; no winner certified"}
    _write_json(destination / "summary.json", summary)
    return summary


def compare_grades(rows: list[dict], grade_document: dict, *, manifest: dict) -> dict[str, Any]:
    """Import matched binary or per-criterion rubric grades without any model call.

    Missing/invalid grades score zero in the operational fixed-denominator view;
    an incomplete or failed panel cannot certify an accuracy winner. Identity
    mismatches and duplicates are hard errors rather than silently mispaired rows.
    """
    if not isinstance(manifest, dict) or not isinstance(manifest.get("run_id"), str):
        raise ValueError("The frozen run manifest is required")
    manifest_rows = _list(manifest.get("expected_rows"), "manifest expected_rows")
    if (len(manifest_rows) != manifest.get("planned_answer_rows") or
            len(manifest_rows) != manifest.get("questions", 0) * manifest.get("repeats", 0) * len(ARMS)):
        raise ValueError("Manifest planned row counts are inconsistent")
    frozen = {}
    for entry in manifest_rows:
        if entry["row_id"] in frozen or entry["row_id"] != _row_id(manifest, entry, entry["repeat"], entry["arm"]):
            raise ValueError("Invalid or duplicate manifest row identity")
        frozen[entry["row_id"]] = entry
    _object(grade_document, {"schema_version", "protocol", "rows"},
            {"schema_version", "protocol", "rows"}, "grades")
    if type(grade_document["schema_version"]) is not int or grade_document["schema_version"] != 1:
        raise ValueError("Only grades schema_version 1 is supported")
    protocol = grade_document["protocol"]
    _object(protocol, {"id", "kind", "model", "prompt_sha256", "revision", "temperature"},
            {"id", "kind", "model", "prompt_sha256"}, "grading protocol")
    for key in ("id", "model", "prompt_sha256"):
        _string(protocol[key], f"protocol.{key}")
    if protocol["kind"] not in {"binary", "rubric"}:
        raise ValueError("Grading kind must be binary or rubric")
    sha = protocol["prompt_sha256"]
    if len(sha) != 64 or any(character not in "0123456789abcdef" for character in sha):
        raise ValueError("Protocol prompt_sha256 must be a lowercase SHA256 digest")
    _list(rows, "answer rows")
    expected = {}
    for row in rows:
        if row["row_id"] in expected:
            raise ValueError("Duplicate answer row_id")
        if row["arm"] not in ARMS or type(row["repeat"]) is not int or row["repeat"] < 0:
            raise ValueError("Invalid answer row identity")
        entry = frozen.get(row["row_id"])
        if (entry is None or row.get("run_id") != manifest["run_id"] or
                any(row[key] != entry[key] for key in ("qid", "repeat", "arm", "rubric_criterion_ids"))):
            raise ValueError("Answer row does not match the frozen manifest")
        if row["output_sha256"] != digest({"answer": row["answer"], "status": row["status"]}):
            raise ValueError("Answer output hash does not match content")
        expected[row["row_id"]] = row
    if set(expected) != set(frozen):
        raise ValueError("Answer rows are incomplete against the frozen manifest; retain the full planned denominator")
    question_hashes = {}
    for row in rows:
        # Retrieval failed questions legitimately share null evidence hashes.
        if row["qid"] in question_hashes and question_hashes[row["qid"]] != row.get("evidence_sha256"):
            raise ValueError("Compared answers do not share the same frozen evidence")
        question_hashes[row["qid"]] = row.get("evidence_sha256")
    grades = {}
    identity_keys = ("row_id", "qid", "repeat", "arm", "output_sha256")
    for grade in _list(grade_document["rows"], "grade rows", nonempty=False):
        _object(grade, {*identity_keys, "label", "scores"}, set(identity_keys), "grade row")
        rid = grade["row_id"]
        if rid in grades or rid not in expected:
            raise ValueError("Duplicate or unknown grade row_id")
        if any(grade[key] != expected[rid][key] for key in identity_keys):
            raise ValueError("Grade identity does not match the answer row")
        grades[rid] = grade
    scores, missing, invalid = {}, 0, 0
    for rid, row in expected.items():
        grade, valid, score = grades.get(rid), False, 0.0
        if grade is None:
            missing += 1
        elif protocol["kind"] == "binary":
            valid = (isinstance(grade.get("label"), str)
                     and grade["label"] in {"CORRECT", "WRONG"} and "scores" not in grade)
            score = float(grade.get("label") == "CORRECT") if valid else 0.0
        else:
            criteria, values = row.get("rubric_criterion_ids", []), grade.get("scores")
            if not criteria:
                raise ValueError("Rubric grading requires each row's frozen criterion IDs")
            valid = (isinstance(values, dict) and set(values) == set(criteria) and "label" not in grade
                     and all(type(value) in (int, float) and value in (0.0, 0.5, 1.0) for value in values.values()))
            score = sum(values.values()) / len(criteria) if valid else 0.0
        if grade is not None and not valid:
            invalid += 1
        scores[rid] = score if row["status"] == "ok" else 0.0
    by_arm, paired = {}, {}
    for row in rows:
        key = row["qid"], row["repeat"]
        if row["arm"] in paired.setdefault(key, {}):
            raise ValueError("Duplicate question/repeat/arm combination")
        paired[key][row["arm"]] = scores[row["row_id"]]
    if any(set(pair) != set(ARMS) for pair in paired.values()):
        raise ValueError("Every question/repeat requires both planned arms")
    for arm in ARMS:
        selected = [row for row in rows if row["arm"] == arm]
        repeats = sorted({row["repeat"] for row in selected})
        repeated = [{"repeat": repeat,
                     "score": sum(scores[row["row_id"]] for row in selected if row["repeat"] == repeat)
                              / sum(row["repeat"] == repeat for row in selected)} for repeat in repeats]
        by_arm[arm] = {"rows": len(selected),
                       "score": sum(scores[row["row_id"]] for row in selected) / len(selected),
                       "by_repeat": repeated,
                       "median_repeat_score": statistics.median(row["score"] for row in repeated)}
    operational = sum(row["status"] != "ok" for row in rows)
    degraded = sum(bool(row.get("degraded_extraction")) for row in rows)
    return {"schema_version": 1, "run_id": manifest["run_id"],
            "protocol": deepcopy(protocol), "protocol_sha256": digest(protocol),
            "metric": "binary_accuracy" if protocol["kind"] == "binary" else "macro_question_rubric_mean",
            "planned_rows": manifest["planned_answer_rows"], "missing_grades": missing, "invalid_grades": invalid,
            "failed_rows": operational, "degraded_rows": degraded, "arms": by_arm,
            "paired_gains": sum(p[ARMS[1]] > p[ARMS[0]] for p in paired.values()),
            "paired_losses": sum(p[ARMS[1]] < p[ARMS[0]] for p in paired.values()),
            "paired_ties": sum(p[ARMS[1]] == p[ARMS[0]] for p in paired.values()),
            "complete_operational_panel": missing + invalid + operational + degraded == 0,
            "winner_certified": False,
            "qualification": "Descriptive paired scores only; missing/invalid grades score zero operationally. "
                             "Repeat runs do not add independent conversations or establish statistical significance."}
