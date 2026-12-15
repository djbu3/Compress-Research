"""Export retrieved LoCoMo turns from v0.3.0 complete-arm journals, offline.

Run with the sibling mnemo_luna package on PYTHONPATH. One step adds all
retrieved turns from one more session in source order. The optional fixed Luna
brief has seen the whole bundle already. Those trajectories measure the value
of additional quotations, not what the reader knew at each historical date.
"""

from __future__ import annotations

import argparse
import json
import os
import sqlite3
from contextlib import closing
from pathlib import Path

from mnemo_luna.brief import structured_brief
from mnemo_luna.calendar_tools import render_calculations
from mnemo_luna.locomo import DEV, load_locomo
from mnemo_luna.memory import Memory
from mnemo_luna.prompts import structured_distill_messages
from mnemo_luna.schema import normalize_turns
from mnemo_luna.transport import digest

from .io_utils import sha, write_json, write_jsonl


def _get(db, namespace, key):
    row = db.execute(
        "SELECT payload FROM cache WHERE namespace=? AND key=?", (namespace, key)
    ).fetchone()
    if row is None:
        raise ValueError(f"Missing {namespace} record in v0.3 journal")
    return json.loads(row[0])


def _histories(data, manifest, repeat):
    pipeline = manifest.get("pipelines", {}).get("complete", {})
    if (
        manifest.get("protocol") != "locomo-v03"
        or not pipeline.get("compiler")
        or not 0 <= repeat < manifest["repeats"]
    ):
        raise ValueError("Expected a v0.3 complete compiler arm and a valid repeat")
    # The native runner accepts a single conversation, dev, reserved, or all.
    groups = [
        data,
        [h for h in data if h["user_id"] in DEV],
        [h for h in data if h["user_id"] not in DEV],
        *([h] for h in data),
    ]
    for group in groups:
        if (
            group
            and len(group) == manifest["histories"]
            and digest(group) == manifest["data_sha256"]
        ):
            if sum(len(h["questions"]) for h in group) != manifest["questions"]:
                break
            return group
    raise ValueError("Dataset or question plan differs from the bank manifest")


def _initial(db, manifest, row, bundle, question):
    if (
        row.get("distillation") != "valid"
        or not manifest["pipelines"]["complete"]["structured_brief"]
    ):
        raise ValueError("A validated complete-arm structured brief is required for every question")
    ctx = Memory._evidence(bundle, question, manifest["statement_annotations"])
    messages = structured_distill_messages(question, ctx)
    distiller = manifest["models"]["distiller"]
    key = digest([[row["qid"], row["repeat"], "complete"], "distill", distiller, messages, True])
    saved = _get(db, "responses", key)
    receipt = saved["receipt"]
    if (
        saved["request"] != messages
        or digest(saved["text"]) != saved["sha256"]
        or receipt["stage"] != "distill"
        or receipt["status"] != "ok"
        or receipt["finish_reason"] != "stop"
        or receipt["returned_model"] != distiller["model"]
        or not any(
            r["stage"] == "distill"
            and r["request_sha256"] == receipt["request_sha256"]
            and r["generation_id"] == receipt["generation_id"]
            for r in row["receipts"]
        )
    ):
        raise ValueError("Mismatched cached distillation request, response or receipt")
    body = json.loads(saved["text"])
    plans = body.pop("calculations", [])
    brief = structured_brief(body, {t["id"] for t in bundle["sources"]})
    text = "Model-derived brief\n" + brief["brief"]
    text += "\nUnresolved: " + json.dumps(brief["uncertainties"], ensure_ascii=False)
    if plans:
        text += "\n" + render_calculations(plans, bundle)
    return text


def _sources(history):
    return {
        turn["id"]: {**turn, "session_id": s["session_id"], "reported_at": s["reported_at"]}
        for s in history["sessions"]
        for turn in normalize_turns(s["messages"], s["session_id"])
    }


def _increments(bundle, originals, *, mode="hybrid_rrf"):
    trace = bundle["trace"]
    if trace["retrieval_mode"] != mode or not trace.get("compiler"):
        raise ValueError("Expected hybrid retrieval with the v0.3 compiler")
    selected = bundle["sources"]
    ids = {s["id"] for s in selected}
    if (
        len(ids) != len(selected)
        or len(ids) != trace["source_count"]
        or not ids <= originals.keys()
        or any(s != originals[s["id"]] for s in selected)
    ):
        raise ValueError("Unverified, duplicated, or mismatched retrieved source")
    groups = {}
    for tid, turn in originals.items():
        if tid in ids:
            groups.setdefault(turn["session_id"], []).append(
                f"[{tid}] reported={turn['reported_at']} {turn['speaker']}: {turn['content']}"
            )
    return ["\n".join(lines) for lines in groups.values()] or ["[No retrieved sources]"]


def export(data_path, banks, out, repeat=0, with_brief=False):
    data = load_locomo(data_path, "all")
    cases, targets, seen = [], [], set()
    protocols = set()
    manifests = []
    for bank in banks:
        manifest = json.loads((bank / "manifest.json").read_text(encoding="utf-8"))
        relevant = {
            k: manifest[k] for k in ("models", "distill", "statement_annotations", "code_sha256")
        }
        relevant["complete"] = manifest["pipelines"].get("complete")
        protocols.add(digest(relevant))
        if len(protocols) > 1:
            raise ValueError("Mixed writer/retrieval protocols. Run separate exports.")
        manifests.append(sha(bank / "manifest.json"))
        url = (bank / "private.sqlite3").resolve().as_uri() + "?mode=ro"
        with closing(sqlite3.connect(url, uri=True)) as db:
            db.execute("BEGIN")  # one consistent read, including resumed runs
            for h in _histories(data, manifest, repeat):
                uid = h["user_id"]
                if uid in seen:
                    raise ValueError("Repeated source conversation across banks")
                seen.add(uid)
                originals = _sources(h)
                for q in h["questions"]:
                    qid = q["qid"]
                    bundle = _get(db, "evidence", digest([qid, "complete"]))
                    rows = [
                        r
                        for r in _get(db, "rows", qid)
                        if r["qid"] == qid and r["arm"] == "complete" and r["repeat"] == repeat
                    ]
                    if (
                        len(rows) != 1
                        or bundle["user_id"] != uid
                        or digest(bundle) != rows[0]["evidence_sha256"]
                    ):
                        raise ValueError("Missing or mismatched v0.3 evidence/answer pair")
                    memories = _increments(bundle, originals)
                    initial = (
                        _initial(db, manifest, rows[0], bundle, q["question"]) if with_brief else ""
                    )
                    cases.append(
                        dict(
                            id=qid,
                            group=uid,
                            question=q["question"],
                            initial=initial,
                            memories=memories,
                            choices=[],
                        )
                    )
                    targets.append(dict(id=qid, gold=q["gold"]))
    if not cases:
        raise ValueError("No eligible questions")
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    write_jsonl(out / "inputs.jsonl", cases)
    write_jsonl(out / "targets.jsonl", targets)
    write_json(
        out / "provenance.json",
        dict(
            protocol=next(iter(protocols)),
            manifests=manifests,
            fixed_brief=with_brief,
            repeat=repeat,
            dataset=sha(data_path),
            inputs=sha(out / "inputs.jsonl"),
            targets=sha(out / "targets.jsonl"),
        ),
    )
    return {
        "questions": len(cases),
        "histories": len(seen),
        "repeat": repeat,
        "fixed_brief": with_brief,
        "steps": sum(len(c["memories"]) for c in cases),
    }


def main():
    os.umask(0o077)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--bank", type=Path, nargs="+", required=True)
    p.add_argument("--data", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--repeat", type=int, default=0)
    p.add_argument("--with-brief", action="store_true")
    args = p.parse_args()
    print(json.dumps(export(args.data, args.bank, args.out, args.repeat, args.with_brief)))


if __name__ == "__main__":
    main()
