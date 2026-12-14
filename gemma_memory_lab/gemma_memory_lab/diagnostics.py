"""Retrospective source-link diagnostics only. Never an answer evaluation.

Build memory from stripped sources, retrieve with question text alone, then
compare occurrence IDs against the evaluation annotations in a separate pass.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re

from . import adapters
from .config import atomic_json, code_identity, digest
from .data import _validated_questions
from .metrics import paired_comparison
from .retrieval import Retriever
from .runner import select_questions
from .writer import build_memory


def _flatten(value):
    if isinstance(value, dict):
        for entry in value.values():
            yield from _flatten(entry)
    elif isinstance(value, list):
        for entry in value:
            yield from _flatten(entry)
    elif isinstance(value, (int, str)):
        yield str(value)
    elif value is not None:
        raise ValueError("Invalid source reference")


def labels(kind, raw, questions):
    """Evaluator-only. Missing or ambiguous annotations cannot establish coverage."""
    out = {}
    if kind == "locomo":
        for n, h in enumerate(raw):
            key = h.get("sample_id", f"conversation-{n}")
            for i, qa in enumerate(h["qa"]):
                refs = set()
                for entry in qa.get("evidence", []):
                    if not re.fullmatch(r"D\d+:\d+(?:[;\s,]+D\d+:\d+)*", entry.strip()):
                        refs = None
                        break
                    refs.update((None, token) for token in re.findall(r"D\d+:\d+", entry))
                out[f"{key}:{i}"] = refs
    elif kind == "longmemeval":
        for q in raw:
            out[str(q["question_id"])] = {
                (f"s{i}", str(j)) for i, session in enumerate(q["haystack_sessions"])
                for j, t in enumerate(session) if t.get("has_answer") is True}
    elif kind == "beam":
        cases = [case for group in raw[1].values() for case in group]
        for question, case in zip(questions, cases, strict=True):
            out[question["qid"]] = {(None, t) for t in _flatten(case.get("source_chat_ids"))}
    return out


def _turn(item, kind):
    md = item["metadata"]
    if md.get("subtype") != "turn_raw":
        return None
    return (md["session"] if kind == "longmemeval" else None, md["dia_id"])


def measure(refs, kind, bank, arms):
    locations = defaultdict(list)
    for i, it in enumerate(bank):
        ref = _turn(it, kind)
        if ref:
            locations[ref].append(i)
    if not refs:
        return {"status": "malformed" if refs is None else "unmarked"}
    needed = {locations[ref][0] for ref in refs if len(locations[ref]) == 1}
    result = {"status": "eligible" if len(needed) == len(refs) else "source_gap",
              "required": len(refs), "stored": len(needed)}
    if result["status"] == "eligible":
        result["hits"] = {name: len(needed.intersection(indices)) for name, indices in arms.items()}
        result["sizes"] = {name: len(set(indices)) for name, indices in arms.items()}
    return result


def summarize_links(rows):
    valid = [r for r in rows if r["status"] == "eligible"]
    summary = {"planned": len(rows), "status": dict(Counter(r["status"] for r in rows)),
               "structural_only": True, "arms": {}}
    for arm in valid[0]["hits"] if valid else []:
        report = {}
        for label, subset in (("all", valid), ("multi", [r for r in valid if r["required"] > 1])):
            report[label] = {
                "n": len(subset),
                "all_marked": sum(r["hits"][arm] == r["required"] for r in subset),
                "some_missing": sum(0 < r["hits"][arm] < r["required"] for r in subset),
                "none": sum(r["hits"][arm] == 0 for r in subset),
                "marked_retrieved": sum(r["hits"][arm] for r in subset),
                "marked_total": sum(r["required"] for r in subset)}
        for base in ("raw", "same_size", "linked"):
            if base == arm or base not in valid[0]["hits"]:
                continue
            paired = paired_comparison([{
                "qid": r["qid"], "group_id": r["group_id"], "status": "ok",
                "score": int(r["hits"][arm] == r["required"]),
                "baseline_score": int(r["hits"][base] == r["required"])} for r in valid])
            report["vs_" + base] = {k: paired[k] for k in (
                "fixes", "regressions", "ties", "paired_n", "delta_pp", "ci95_pp", "source_groups")}
        summary["arms"][arm] = report
    return summary


def audit(kind, data, split, partition, out, depth, linked=False, rerank=False):
    if out.exists():
        raise ValueError("Preserve existing audits. Use a new output path.")
    if rerank and not linked:
        raise ValueError("--rerank also requires --linked")
    if kind == "beam":
        raw = [json.loads((data / f).read_bytes()) for f in ("chat.json", "probes.json")]
        sources, questions, report = adapters.beam(*raw)
        source_hash = digest(raw)
    else:
        original = data.read_bytes()
        source_hash = hashlib.sha256(original).hexdigest()
        raw = json.loads(original)
        del original
        sources, questions, report = getattr(adapters, kind)(raw)
    questions = _validated_questions(questions, emit_warning=False)
    selected = select_questions(questions, split, partition)
    targets = labels(kind, raw, questions)
    del raw
    requests = defaultdict(list)
    for q in selected:
        requests[q["bank_key"]].append((q["qid"], q["question"]))
    rows, totals = [], Counter()
    for history in sources["histories"]:
        key = history["bank_key"]
        if key not in requests:
            continue
        bank = build_memory({"histories": [history]})["banks"][key]
        retriever = Retriever(bank, mode="bm25")
        totals["source_items"] += len(bank)
        totals["sessions"] += len(history["sessions"])
        if linked:
            from .links import build_links, expand_links
            bank = build_links(bank)
            totals["annotated_items"] += sum(bool(it["metadata"].get("temporal_annotations")) for it in bank)
            if rerank:
                attributed = Retriever(bank, mode="speaker")
                dialogue = Retriever(bank, mode="dialogue")
        for qid, text in requests[key]:
            ranking = retriever.search(text, len(bank))
            arms = {"raw": ranking[:depth]}
            if linked:
                arms["linked"] = expand_links(bank, arms["raw"])
                # For short positive rankings include zero-score ties in bank
                # order. The size control then always contains exactly as many
                # distinct source occurrences as the expanded arm.
                n = len(arms["linked"])
                positive = set(ranking)
                tied = [i for i in range(len(bank)) if i not in positive]
                arms["same_size"] = (ranking + tied)[:n]
                totals["queries_needing_zero_ties"] += int(n > len(ranking))
                if rerank:
                    arms["speaker"] = attributed.search(text, depth)
                    arms["dialogue"] = dialogue.search(text, depth)
                    arms["speaker_linked"] = expand_links(bank, arms["speaker"])
                    arms["dialogue_linked"] = expand_links(bank, arms["dialogue"])
            result = measure(targets[qid], kind, bank, arms)
            rows.append({"qid": qid, "group_id": history["group_id"], **result})
    if Counter(r["qid"] for r in rows) != Counter(q["qid"] for q in selected):
        raise ValueError("Source histories failed to cover the exact panel")
    summary = summarize_links(rows)
    manifest = {"diagnostic": "raw_turn_id_coverage_only", "code": code_identity(),
                "dataset": kind, "source": source_hash, "split": digest(json.loads(split.read_text())),
                "partition": partition, "depth": depth, "linked": linked,
                "rerank": rerank, "preparation": report,
                "writer": dict(totals), "rows_sha256": digest(rows)}
    atomic_json(out, {"manifest": manifest, "summary": summary, "rows": rows})
    print(json.dumps({"manifest": manifest, "summary": summary}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--format", choices=("locomo", "longmemeval", "beam"), required=True)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--split", required=True, type=Path)
    parser.add_argument("--partition", choices=("dev", "holdout"), default="dev")
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--depth", type=int, default=40)
    parser.add_argument("--linked", action="store_true")
    parser.add_argument("--rerank", action="store_true")
    args = parser.parse_args()
    if args.depth < 1:
        parser.error("depth must be positive")
    audit(args.format, args.data, args.split, args.partition, args.out, args.depth, args.linked, args.rerank)
