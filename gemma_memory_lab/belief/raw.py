"""LoCoMo raw-turn control via Mnemo v0.3 lexical retrieval. No journal or API needed."""

import argparse
import json
import os
from pathlib import Path

from mnemo_luna.locomo import load_locomo
from mnemo_luna.retrieval import retrieve
from mnemo_luna.schema import normalize_turns

from .io_utils import sha, write_json, write_jsonl
from .mnemo import _increments, _sources


def export(data, out, split="all"):
    cases, targets = [], []
    histories = load_locomo(data, split)
    for h in histories:
        sessions = [
            dict(
                session_id=s["session_id"],
                reported_at=s["reported_at"],
                turns=normalize_turns(s["messages"], s["session_id"]),
            )
            for s in h["sessions"]
        ]
        originals = _sources(h)
        for q in h["questions"]:
            # Only raw dialogue, supplied captions and the question enter retrieval.
            bundle = retrieve(
                sessions, q["question"], k=40, neighbor_turns=1, compiler=True, lexical=True
            )
            records = _increments(bundle, originals, mode="bm25")
            cases.append(
                dict(
                    id=q["qid"],
                    group=h["user_id"],
                    question=q["question"],
                    initial="",
                    memories=records,
                    choices=[],
                )
            )
            targets.append(dict(id=q["qid"], gold=q["gold"]))
    if not cases:
        raise ValueError("No eligible questions")
    out.mkdir(parents=True, exist_ok=False, mode=0o700)
    write_jsonl(out / "inputs.jsonl", cases)
    write_jsonl(out / "targets.jsonl", targets)
    report = dict(
        protocol="raw-lexical-v03",
        split=split,
        questions=len(cases),
        histories=len(histories),
        steps=sum(len(c["memories"]) for c in cases),
        dataset=sha(data),
        inputs=sha(out / "inputs.jsonl"),
        targets=sha(out / "targets.jsonl"),
    )
    write_json(out / "provenance.json", report)
    return report


def main():
    os.umask(0o077)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--split", default="all", help="all, dev, reserved, or one conversation ID")
    print(json.dumps(export(**vars(p.parse_args()))))


if __name__ == "__main__":
    main()
