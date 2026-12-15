"""Private LoCoMo loading and paired, offline evidence diagnostics.

Only turns and supplied image captions enter the index. The historical selections
are frozen for every session before scoring any questions. The proxy measures
overlap with earlier QA evidence, not whether a dialogue really needs that context.
"""
from __future__ import annotations

import argparse
from functools import partial
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re

from .history import HistoryIndex
from .retrieval import retrieve
from .schema import normalize_turns, scoped_id


DEV = frozenset({"conv-41", "conv-43", "conv-47", "conv-49"})
K = 40
PRIOR_K = 5


def _evidence(labels, lookup):
    """All or none. Only separators, redundant colons and zero padding are repaired."""
    if not labels:
        return [], "empty"
    if not isinstance(labels, list):
        return [], "malformed"
    result = {}
    changed = False
    for item in labels:
        if not isinstance(item, str) or not item.strip():
            return [], "malformed"
        if item in lookup:
            result[lookup[item]] = None
            continue
        changed = True
        for token in re.split(r"[;\s]+", item.strip()):
            match = re.fullmatch(r"D:?(\d+):(\d+)", token)
            if not match:
                return [], "malformed"
            key = f"D{int(match[1])}:{int(match[2])}"
            if key not in lookup:
                return [], "missing_turn"
            result[lookup[key]] = None
    return list(result), "normalized" if changed else "exact"


def _sessions(conversation):
    ids = sorted(int(match[1]) for key in conversation
                 if (match := re.fullmatch(r"session_(\d+)", key)))
    if not ids or ids != list(range(1, len(ids) + 1)):
        raise ValueError("Missing or nonconsecutive LoCoMo sessions")
    previous = None
    sessions, lookup = [], {}
    for index in ids:
        key = f"session_{index}"
        sid = f"S{index}"
        when = datetime.strptime(conversation[key + "_date_time"], "%I:%M %p on %d %B, %Y")
        if previous and when < previous:
            raise ValueError("LoCoMo dates conflict with session order")
        previous = when
        messages = []
        for turn in conversation[key]:
            did = turn["dia_id"]
            if did in lookup:
                raise ValueError("Duplicate local LoCoMo dialogue ID")
            lookup[did] = scoped_id(sid, "turn", did)
            # Two human speakers. Do not label one of them an assistant.
            msg = {"role": "user", "speaker": turn["speaker"], "dia_id": did, "content": turn["text"]}
            if turn.get("blip_caption"):
                msg["blip_caption"] = turn["blip_caption"]
            messages.append(msg)
        if not messages:
            raise ValueError("Empty LoCoMo session")
        sessions.append({"session_id": sid, "reported_at": when.date().isoformat(), "messages": messages})
    return sessions, lookup


def load_locomo(path, split="dev"):
    """Return original-order session inputs and distinct evaluator-only QA rows."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    users = [sample["sample_id"] for sample in data]
    if len(users) != len(set(users)) or split not in {"dev", "reserved", "all", *users}:
        raise ValueError("Duplicate histories or unknown LoCoMo split")
    histories = []
    for sample in data:
        uid = sample["sample_id"]
        if split not in {"all", uid, "dev" if uid in DEV else "reserved"}:
            continue
        sessions, lookup = _sessions(sample["conversation"])
        questions = []
        for i, row in enumerate(sample["qa"]):
            category = row["category"]
            if type(category) is not int or category not in range(1, 6):
                raise ValueError("Unknown LoCoMo category")
            if category == 5:
                continue
            if (not isinstance(row["question"], str) or not row["question"].strip()
                    or type(row["answer"]) not in (int, str)):
                raise ValueError("Malformed LoCoMo question or answer")
            evidence, status = _evidence(row.get("evidence"), lookup)
            questions.append({"qid": f"{uid}:{i}", "question": row["question"], "gold": str(row["answer"]),
                              "category": category, "evidence": evidence, "evidence_status": status})
        histories.append({"user_id": uid, "sessions": sessions, "questions": questions})
    if not histories:
        raise ValueError("No matching LoCoMo histories")
    return histories


def _paired(expected, control, candidate):
    a, b = set(control), set(candidate)
    hit_a, hit_b = expected <= a, expected <= b
    return Counter(questions=1, annotated_turns=len(expected), control_sources=len(a),
                   candidate_sources=len(b), control_turn_hits=len(a & expected),
                   candidate_turn_hits=len(b & expected), control_complete=int(hit_a),
                   candidate_complete=int(hit_b), gains=int(hit_b and not hit_a),
                   losses=int(hit_a and not hit_b), control_any=int(bool(expected & a)),
                   candidate_any=int(bool(expected & b)))


def _ranked(bundle):
    return list(dict.fromkeys(s for item in bundle["items"] for s in item["source_ids"]))


def _evaluate_history(history, *, variant="compiler"):
    sessions = [{"session_id": s["session_id"], "reported_at": s["reported_at"],
                 "turns": normalize_turns(s["messages"], s["session_id"])} for s in history["sessions"]]
    # Freeze prior turns for every session without ever consulting the evaluation labels.
    index = HistoryIndex(sessions)
    previous, source_index, choices = [], {}, []
    for i, session in enumerate(sessions):
        sid = session["session_id"]
        selected = [row["id"] for row in index.select(sid, k=PRIOR_K)]
        if not set(selected) <= source_index.keys():
            raise ValueError("Current or future writer context")
        choices.append((previous[-PRIOR_K:], selected))
        for turn in session["turns"]:
            previous.append(turn["id"])
            source_index[turn["id"]] = i

    stats = {"total": Counter(sessions=len(sessions), turns=len(previous), histories=1),
             "evidence_labels": Counter(), "categories": Counter(),
             "expanded": Counter(), "direct": Counter(), "matched": Counter(), "prior_proxy": Counter()}
    for q in history["questions"]:
        stats["total"]["eligible_questions"] += 1
        stats["categories"][str(q["category"])] += 1
        stats["evidence_labels"][q["evidence_status"]] += 1
        bundles = [retrieve(sessions, q["question"], k=K, neighbor_turns=1,
                            compiler=arm and variant in ("compiler", "combined", "factorial"),
                            lexical=arm and variant in ("lexical", "combined", "factorial"))
                   for arm in (False, True)]
        expected = set(q["evidence"])
        if not expected:
            continue
        a, b = [_ranked(bundle) for bundle in bundles]
        if variant == "factorial":
            # Use one source count across all four arms. Evaluate the marginal effect
            # of each intervention even when the other one is switched on.
            lexical, compiled = [_ranked(retrieve(sessions, q["question"], k=K, neighbor_turns=1,
                                                  compiler=c, lexical=not c)) for c in (False, True)]
            common = min(K, len(a), len(b), len(lexical), len(compiled))
            for name, base, proposed in (
                    ("lexical", a, lexical), ("compiler", a, compiled), ("combined", a, b),
                    ("compiler_given_lexical", lexical, b), ("lexical_given_compiler", compiled, b)):
                paired = _paired(expected, base[:common], proposed[:common])
                stats.setdefault("common_" + name, Counter()).update(paired)
                if name == "combined":
                    stats.setdefault("common_category_" + str(q["category"]), Counter()).update(paired)
        stats["direct"].update(_paired(expected, a, b))
        n = min(K, len(a), len(b))
        stats["matched"].update(_paired(expected, a[:n], b[:n]))
        stats["matched"]["fewer_than_40"] += int(n < K)
        expanded = _paired(expected, *[[s["id"] for s in bundle["sources"]] for bundle in bundles])
        stats["expanded"].update(expanded)
        stats.setdefault("expanded_category_" + str(q["category"]), Counter()).update(expanded)
        last = max(source_index[t] for t in expected)
        earlier = {t for t in expected if source_index[t] < last}
        if earlier:
            stats["prior_proxy"].update(_paired(earlier, *choices[last]))
    return history["user_id"], stats


def _aggregate(results):
    combined = {}
    for stats in results:
        for key, values in stats.items():
            combined.setdefault(key, Counter()).update(values)
    return combined


def evaluate(path, split="dev", workers=1, variant="compiler"):
    if variant not in {"compiler", "lexical", "combined", "factorial"}:
        raise ValueError("Unknown variant")
    compute = partial(_evaluate_history, variant=variant)
    histories = load_locomo(path, split)
    if type(workers) is not int or workers < 1:
        raise ValueError("Workers must be positive")
    if workers == 1:
        rows = dict(map(compute, histories))
    else:
        with ProcessPoolExecutor(max_workers=min(workers, len(histories))) as pool:
            rows = dict(pool.map(compute, histories))
    return {
        "data_sha256": hashlib.sha256(Path(path).read_bytes()).hexdigest(),
        "split": split, "variant": variant, "answer_accuracy_measured": False, "model_requests": 0,
        "mode": "raw dialogue and supplied BLIP captions, lexical BM25, no extractions",
        "k": K, "neighbor_turns": 1, "prior_k": PRIOR_K,
        "metrics": {
            **({"common": "Same per-question depth across strict, lexical, compiler and combined, up to 40 unique turns. Other metrics use strict vs combined."}
               if variant == "factorial" else {}),
            "direct": "All distinct source IDs of the top 40 items, before neighboring turns",
            "expanded": "All source turns after expanding each side by one neighbor",
            "matched": "First min(40, direct control sources, direct candidate sources) distinct turns in item order",
            "prior_proxy": "Latest annotated session. Previous five turns vs sparse selection of up to five "
                           "earlier turns. Only earlier annotated turns count as targets.",
            "denominator": "Eligible categories 1-4. Evidence metrics require nonempty fully resolvable annotations.",
        },
        "summary": _aggregate(rows.values()),
        "by_split": {key: _aggregate(rows[u] for u in rows if (u in DEV) == (key == "dev"))
                     for key in ("dev", "reserved")},
        "by_history": rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--split", default="dev", help="dev, reserved, all, or a sample ID such as conv-30")
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--variant", choices=("compiler","lexical","combined","factorial"), default="compiler")
    args = parser.parse_args()
    report = evaluate(args.data, args.split, args.workers, args.variant)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report["summary"], indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
