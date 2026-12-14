"""Failure-aware accuracy and paired, source-group comparisons.

Operational scores count every planned question, with missing/failed outputs
contributing zero. That convention keeps the denominator honest; it does not
turn an incomplete evaluation into a publishable benchmark score. Such summaries
set ``evaluation_valid`` to false. Paired estimates use complete judged pairs and
explicitly disclose any excluded cases rather than silently changing cohorts.
"""

from __future__ import annotations

from collections import Counter, defaultdict
import math
import random
from typing import Any, Iterable


_STATUS_ALIASES = {
    "judgeerror": "judge_error", "inference_error": "error",
    "generation_error": "error", "failed": "error",
}
_VALID_STATUSES = {"ok", "error", "judge_error", "incomplete", "missing"}


def _rows_and_n(
    rows: Iterable[dict[str, Any]], planned_n: int | None,
) -> tuple[list[dict[str, Any]], int]:
    items = list(rows)
    seen: set[str] = set()
    for row in items:
        if not isinstance(row, dict):
            raise ValueError("Every output row must have a qid")
        identifier = row.get("qid")
        if isinstance(identifier, bool) or not isinstance(identifier, (str, int)) or not str(identifier).strip():
            raise ValueError("Every output row must have a qid")
        qid = str(identifier).strip()
        if qid in seen:
            raise ValueError("Duplicate qid in output rows; summarize repetitions separately")
        seen.add(qid)
    n = len(items) if planned_n is None else planned_n
    if isinstance(n, bool) or not isinstance(n, int) or n < len(items):
        raise ValueError("planned_n must be an integer at least as large as the output row count")
    return items, n


def _score(row: dict[str, Any], prefix: str = "") -> float | None:
    key, label_key = f"{prefix}score", f"{prefix}label"
    label = row.get(label_key)
    label_score = {"CORRECT": 1.0, "WRONG": 0.0}.get(
        str(label).strip().upper()
    ) if label is not None else None
    raw = row.get(key)
    if raw is None:
        return label_score
    if not isinstance(raw, (int, float)):
        return None
    value = float(raw)
    if not math.isfinite(value) or not 0 <= value <= 1:
        return None
    if label is not None and (label_score is None or label_score != value):
        return None
    return value


def _status(row: dict[str, Any], prefix: str = "") -> str:
    status = str(row.get(f"{prefix}status", "ok")).lower().strip()
    status = _STATUS_ALIASES.get(status, status)
    if status not in _VALID_STATUSES:
        return "error"
    if status == "ok" and _score(row, prefix) is None:
        return "judge_error"
    return status


def _group(row: dict[str, Any]) -> str:
    # Missing group information must not silently turn correlated questions into
    # independent groups. One unresolved group yields no inferential interval.
    return str(row.get("group_id") or row.get("bank_key") or "__unresolved_source_group__")


def _percentile(values: list[float], fraction: float) -> float:
    values = sorted(values)
    position = fraction * (len(values) - 1)
    lower, upper = math.floor(position), math.ceil(position)
    return values[lower] + (values[upper] - values[lower]) * (position - lower)


def paired_comparison(
    rows: Iterable[dict[str, Any]], bootstrap_samples: int = 2000, seed: int = 42,
    planned_n: int | None = None,
) -> dict[str, Any]:
    """Compare candidate and matched baseline scores on the same question IDs.

    Rows use ``score`` or ``label`` and ``baseline_score`` or ``baseline_label``.
    Labels are CORRECT/WRONG; numeric scores may be any finite value in [0, 1].
    ``status`` and ``baseline_status`` default to 'ok' but must represent complete
    outputs. Campaign scores are deliberately NOT aliases for baseline scores:
    their judge protocol may differ.

    ``delta`` is the question-weighted candidate-minus-baseline mean over complete
    pairs. The bootstrap samples whole source groups with replacement and
    recomputes that question-weighted mean. It reports no confidence interval for
    fewer than two groups. No confidence interval establishes independence,
    novelty, or an untouched holdout. ``complete`` is false whenever a planned
    question lacks a valid pair. For rubric scores, ``improved`` and ``worsened``
    are reported; binary fixes/regressions additionally require binary scores.
    """
    items, n = _rows_and_n(rows, planned_n)
    if isinstance(bootstrap_samples, bool) or not isinstance(bootstrap_samples, int) or bootstrap_samples < 0:
        raise ValueError("bootstrap_samples must be a nonnegative integer")
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be an integer")
    requested = any(
        "baseline_score" in row or "baseline_label" in row for row in items
    )
    pairs: list[tuple[str, float, float]] = []
    missing_ids: list[str] = []
    for row in items:
        if _status(row) != "ok" or _status(row, "baseline_") != "ok":
            missing_ids.append(str(row["qid"]))
            continue
        candidate, baseline = _score(row), _score(row, "baseline_")
        assert candidate is not None and baseline is not None
        pairs.append((_group(row), candidate, baseline))
    count = len(pairs)
    groups: dict[str, list[float]] = defaultdict(list)
    for group, candidate, baseline in pairs:
        groups[group].append(candidate - baseline)
    complete = n > 0 and count == n
    binary = count > 0 and all(a in (0.0, 1.0) and b in (0.0, 1.0) for _, a, b in pairs)
    improved = sum(a > b for _, a, b in pairs)
    worsened = sum(a < b for _, a, b in pairs)
    candidate_mean = sum(a for _, a, _ in pairs) / count if count else None
    baseline_mean = sum(b for _, _, b in pairs) / count if count else None
    delta = sum(a - b for _, a, b in pairs) / count if count else None
    ci: list[float] | None = None
    if len(groups) >= 2 and bootstrap_samples >= 2:
        rng = random.Random(seed)
        group_values = [groups[g] for g in sorted(groups)]
        totals = [(sum(values), len(values)) for values in group_values]
        samples: list[float] = []
        for _ in range(bootstrap_samples):
            selected = [totals[rng.randrange(len(totals))] for _ in totals]
            samples.append(sum(x[0] for x in selected) / sum(x[1] for x in selected))
        ci = [_percentile(samples, 0.025), _percentile(samples, 0.975)]
    warnings: list[str] = []
    if requested and not complete:
        warnings.append("Incomplete pairs: paired means condition on valid judged pairs and cannot establish a full-cohort gain.")
    if count and len(groups) < 2:
        warnings.append("Fewer than two source groups: no source-group confidence interval is available.")
    if any(not row.get("group_id") for row in items):
        warnings.append("Some source groups were inferred from bank_key or left unresolved; source independence needs an audit.")
    return {
        "available": requested,
        "planned_n": n,
        "paired_n": count,
        "missing_pair_n": n - count,
        "missing_pair_qids": missing_ids,
        "unrepresented_n": n - len(items),
        "complete": complete,
        "evaluation_valid": complete,
        "scope": "complete_judged_pairs_only",
        "candidate_score": candidate_mean,
        "baseline_score": baseline_mean,
        "delta": delta,
        "delta_pp": delta * 100 if delta is not None else None,
        "improved": improved,
        "worsened": worsened,
        "ties": count - improved - worsened,
        "binary": binary,
        "fixes": improved if binary else None,
        "regressions": worsened if binary else None,
        "net_correct": improved - worsened if binary else None,
        "source_groups": len(groups),
        "bootstrap_unit": "source_group",
        "weighting": "question_weighted",
        "bootstrap_samples": bootstrap_samples,
        "bootstrap_seed": seed,
        "ci95": ci,
        "ci95_pp": [x * 100 for x in ci] if ci is not None else None,
        "warnings": warnings,
    }


def summarize(
    rows: Iterable[dict[str, Any]], planned_n: int | None = None,
) -> dict[str, Any]:
    """Summarize one arm/repetition without letting failures disappear.

    The runner should emit one row for every planned qid, including failures. An
    explicit ``planned_n`` additionally detects missing rows. ``operational_score``
    uses the full planned denominator and zero for failures/missing judgments.
    ``successful_score`` is the average on successfully completed, judged rows;
    it is conditional and must not be used alone to select a champion.

    Unknown/missing scores, transport failures, incomplete generations, and absent
    rows invalidate the evaluation. ``question_type``/``category`` only label
    diagnostic summaries and are never inference features or routing oracles.
    Repeated runs should be summarized separately to preserve paired identities.
    """
    items, n = _rows_and_n(rows, planned_n)
    statuses = Counter(_status(row) for row in items)
    missing_n = n - len(items)
    if missing_n:
        statuses["missing"] += missing_n
    successful = [row for row in items if _status(row) == "ok"]
    scores = [_score(row) for row in successful]
    assert all(value is not None for value in scores)
    score_sum = sum(value for value in scores if value is not None)
    judged_n = len(scores)
    complete = n > 0 and judged_n == n
    categories: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in items:
        category = row.get("question_type", row.get("category", "unspecified"))
        categories[str(category) if category is not None else "unspecified"].append(row)
    by_category: dict[str, Any] = {}
    for category, subset in sorted(categories.items()):
        valid = [r for r in subset if _status(r) == "ok"]
        total = sum(_score(r) or 0.0 for r in valid)
        by_category[category] = {
            "planned_n": len(subset),
            "judged_n": len(valid),
            "operational_score": total / len(subset),
            "successful_score": total / len(valid) if valid else None,
            "evaluation_valid": len(valid) == len(subset),
        }
    return {
        "planned_n": n,
        "observed_n": len(items),
        "missing_n": missing_n,
        "successful_n": judged_n,
        "judged_n": judged_n,
        "failed_or_unjudged_n": n - judged_n,
        "status_counts": dict(sorted(statuses.items())),
        "score_sum": score_sum,
        "operational_score": score_sum / n if n else None,
        "successful_score": score_sum / judged_n if judged_n else None,
        "complete": complete,
        "evaluation_valid": complete,
        "invalid_qids": [str(row["qid"]) for row in items if _status(row) != "ok"],
        "category_usage": "diagnostic_only",
        "by_question_type": by_category,
        "paired": paired_comparison(items, planned_n=n),
    }
