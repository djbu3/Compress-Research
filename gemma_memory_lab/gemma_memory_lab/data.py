"""Dataset boundaries and source-group splits for memory-QA experiments.

Reference answers and benchmark labels are evaluator-only data.  Use
``public_question`` at the inference boundary rather than passing a dataset row
directly to a model.  Split generation records an assignment; it cannot certify
that the examples have never influenced development or model training.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
from typing import Any
import warnings


class DataError(ValueError):
    """The supplied dataset is malformed or violates an identity boundary."""


class GroupingWarning(UserWarning):
    """A bank identifier is being used as a provisional source-group key."""


PUBLIC_QUESTION_FIELDS = ("qid", "question", "bank_key", "group_id", "question_date")
_BANK_KEY = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*\Z")


def _canonical(value: Any) -> bytes:
    return json.dumps(
        value, sort_keys=True, ensure_ascii=False, separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")


def _identifier(value: Any, field: str) -> str:
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        raise DataError(f"{field} must be a nonempty string or integer identifier")
    out = str(value).strip()
    if not out:
        raise DataError(f"{field} must not be empty")
    return out


def _validated_questions(rows: list[Any], *, emit_warning: bool) -> list[dict[str, Any]]:
    if not rows:
        raise DataError("The question dataset is empty")
    out: list[dict[str, Any]] = []
    seen: set[str] = set()
    bank_groups: dict[str, str] = {}
    fallback_n = 0
    for index, raw in enumerate(rows):
        if not isinstance(raw, dict):
            raise DataError(f"Question row {index + 1} must be an object")
        row = dict(raw)
        row["qid"] = _identifier(row.get("qid"), "qid")
        if row["qid"] in seen:
            raise DataError(f"Duplicate question ID: {row['qid']}")
        seen.add(row["qid"])
        if not isinstance(row.get("question"), str) or not row["question"].strip():
            raise DataError(f"Question {row['qid']} has no nonempty question text")
        row["bank_key"] = _identifier(row.get("bank_key"), "bank_key")
        if not _BANK_KEY.fullmatch(row["bank_key"]):
            raise DataError(f"Question {row['qid']} has an unsafe bank_key")
        if row.get("group_id") is None or row.get("group_id") == "":
            row["group_id"] = row["bank_key"]
            row["grouping_provenance"] = "bank_key_fallback"
            fallback_n += 1
        else:
            row["group_id"] = _identifier(row["group_id"], "group_id")
            row.setdefault("grouping_provenance", "explicit")
            if row["grouping_provenance"] == "bank_key_fallback":
                fallback_n += 1
        prior_group = bank_groups.setdefault(row["bank_key"], row["group_id"])
        if prior_group != row["group_id"]:
            raise DataError("The same bank_key cannot be assigned to different source groups")
        # Canonical serialization also rejects nonfinite JSON constants such as NaN.
        try:
            _canonical(row)
        except (TypeError, ValueError) as exc:
            raise DataError(f"Question {row['qid']} contains invalid JSON values") from exc
        out.append(row)
    if emit_warning and fallback_n:
        warnings.warn(
            f"{fallback_n} question(s) use bank_key as group_id. This is a provisional "
            "grouping, not evidence of independent source histories. Audit shared "
            "sessions, variants, and training-source overlap before a generalization claim.",
            GroupingWarning,
            stacklevel=3,
        )
    return out


def load_questions(path: str | Path) -> list[dict[str, Any]]:
    """Read a nonempty JSON array or JSONL file without dropping failed cases.

    Required fields are ``qid``, ``question``, and ``bank_key``.  Remaining fields
    are preserved for evaluation, including gold, rubric, campaign answers, and
    category labels. Missing gold is allowed for an inference-only dataset; such
    a run cannot acquire a valid QA score until its evaluator has references.

    Group IDs default to bank keys, with an explicit warning and provenance flag.
    Question IDs must be unique. Missing bank keys are an error rather than a
    reason to silently remove a question from the evaluation denominator.
    """
    path = Path(path)
    raw = path.read_text(encoding="utf-8-sig").strip()
    if not raw:
        raise DataError("The question file is empty")
    if raw.startswith("["):
        try:
            rows = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise DataError(f"Malformed question JSON at line {exc.lineno}") from exc
        if not isinstance(rows, list):
            raise DataError("Question JSON must contain an array")
    else:
        rows = []
        for line_number, line in enumerate(raw.splitlines(), 1):
            if not line.strip():
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise DataError(f"Malformed question JSONL at line {line_number}") from exc
    return _validated_questions(rows, emit_warning=True)


def public_question(question: dict[str, Any]) -> dict[str, Any]:
    """Return only inference-allowed question fields, without altering the input.

    Gold, evidence labels, benchmark abilities, category, campaign predictions,
    scores, and even cached campaign briefs are excluded. A permitted cached
    source-derived brief must enter the pipeline through a separate explicit
    argument with its own provenance check.
    """
    if not isinstance(question, dict):
        raise DataError("Question must be an object")
    return {key: question[key] for key in PUBLIC_QUESTION_FIELDS if key in question}


def load_bank(bank_dir: str | Path, bank_key: str) -> list[dict[str, Any]]:
    """Read ``<key>_bank.json`` or ``<key>.json`` and normalize legacy items.

    Only a filename key is accepted. Both path traversal and symlinks escaping
    ``bank_dir`` are rejected. Empty banks remain empty so the runner can record
    insufficient evidence explicitly instead of silently excluding the question.
    """
    if not isinstance(bank_key, str) or not _BANK_KEY.fullmatch(bank_key):
        raise DataError("bank_key must be a safe filename identifier")
    root = Path(bank_dir).resolve(strict=True)
    if not root.is_dir():
        raise DataError("bank_dir must be a directory")
    for name in (f"{bank_key}_bank.json", f"{bank_key}.json"):
        candidate = root / name
        resolved = candidate.resolve()
        try:
            resolved.relative_to(root)
        except ValueError as exc:
            raise DataError("Bank path escapes bank_dir") from exc
        if not resolved.is_file():
            continue
        try:
            bank = json.loads(resolved.read_text(encoding="utf-8-sig"))
        except json.JSONDecodeError as exc:
            raise DataError(f"Malformed bank JSON at line {exc.lineno}") from exc
        if not isinstance(bank, list):
            raise DataError("Bank JSON must contain an array of memory items")
        from .semantics import normalize_bank
        return normalize_bank(bank)
    raise FileNotFoundError(f"No bank file found for key {bank_key!r} in {root}")


def single_group_development(questions):
    """Keep a connected history intact. This never creates a holdout."""
    rows = _validated_questions(questions, emit_warning=False)
    groups = {q["group_id"]: "dev" for q in rows}
    if len(groups) != 1:
        raise DataError("Use a source-group split for multiple groups")
    manifest = {"data_sha256": hashlib.sha256(_canonical(sorted(rows, key=lambda q: q["qid"]))).hexdigest(),
                "provenance": "retrospective, all dev", "groups": groups,
                "dev": sorted(q["qid"] for q in rows), "holdout": []}
    manifest["manifest_sha256"] = hashlib.sha256(_canonical(manifest)).hexdigest()
    return manifest


def make_split(
    questions: list[dict[str, Any]], seed: int = 42, dev_fraction: float = 0.5,
    provenance: str = "retrospective",
) -> dict[str, Any]:
    """Make a deterministic source-group split and a content-bound manifest.

    Returns ``dev`` and ``holdout`` question-ID lists, ``groups`` mapping each
    source group to its partition, and ``question_groups`` pinning each question
    to its group. At least two source groups are required. The fraction applies
    to groups, so question counts need not be equal. Every input row (including
    references) is bound by ``data_sha256`` without copying references into the
    manifest. The manifest hash excludes only its own hash field.

    ``provenance`` is a recorded declaration, never an automatic certification
    that a holdout is unseen. Freezing this output after exploratory evaluation
    does not undo earlier exposure. Persist this manifest once; do not regenerate
    it after inspecting results or adding examples.
    """
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise DataError("seed must be an integer")
    if isinstance(dev_fraction, bool) or not 0 < dev_fraction < 1:
        raise DataError("dev_fraction must lie strictly between zero and one")
    if not isinstance(provenance, str) or not provenance.strip():
        raise DataError("provenance must be a nonempty declaration")
    rows = _validated_questions(list(questions), emit_warning=False)
    group_ids = sorted({row["group_id"] for row in rows})
    if len(group_ids) < 2:
        raise DataError("At least two independent source groups are needed for a split")
    order = sorted(group_ids, key=lambda group: hashlib.sha256(
        _canonical({"seed": seed, "group_id": group})
    ).hexdigest())
    n_dev = min(len(order) - 1, max(1, int(len(order) * dev_fraction + 0.5)))
    dev_groups = set(order[:n_dev])
    groups = {g: ("dev" if g in dev_groups else "holdout") for g in group_ids}
    rows.sort(key=lambda row: row["qid"])
    manifest: dict[str, Any] = {
        "schema_version": 1,
        "seed": seed,
        "dev_fraction": dev_fraction,
        "provenance": provenance.strip(),
        "generalization_status": "not_established_by_split_generation",
        "data_sha256": hashlib.sha256(_canonical(rows)).hexdigest(),
        "dev": [r["qid"] for r in rows if groups[r["group_id"]] == "dev"],
        "holdout": [r["qid"] for r in rows if groups[r["group_id"]] == "holdout"],
        "groups": groups,
        "question_groups": {r["qid"]: r["group_id"] for r in rows},
        "grouping_requires_audit": any(
            r["grouping_provenance"] == "bank_key_fallback" for r in rows
        ),
        "notes": [
            "Bank-key grouping does not establish independence of shared source sessions.",
            "Question variants and shared training sources must remain in the same source group.",
            "A retrospective split cannot establish untouched validation for an existing method.",
        ],
    }
    manifest["manifest_sha256"] = hashlib.sha256(_canonical(manifest)).hexdigest()
    return manifest
