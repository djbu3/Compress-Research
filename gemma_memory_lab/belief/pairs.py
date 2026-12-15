"""Private LoCoMo speaker-swap review. Oracle excerpts, never a retrieval score."""

import argparse
import hashlib
import json
import os
import re
from collections import Counter
from pathlib import Path

from .io_utils import write_jsonl


def review_rows(samples):
    """Match each unlabelled swap once even if a standard QA row is duplicated."""
    seen = set()
    for sample in samples:
        group = sample["sample_id"]
        c = sample["conversation"]
        a, b = c["speaker_a"], c["speaker_b"]
        names = re.compile(r"\b(" + re.escape(a) + "|" + re.escape(b) + r")\b")
        standard = {
            (q["question"], tuple(q["evidence"]))
            for q in sample["qa"]
            if q["category"] in (1, 2, 3, 4) and q.get("evidence")
        }
        windows, turns = {}, {}
        for key in c:
            if not re.fullmatch(r"session_\d+", key):
                continue
            session = c[key]
            for i, turn in enumerate(session):
                tid = turn["dia_id"]
                if tid in windows:
                    raise ValueError("Duplicate source turn")
                # Never expose the image search query or mark the annotated turn.
                line = f"{c[key + '_date_time']} | {turn['speaker']}: {turn['text']}"
                if turn.get("blip_caption"):
                    line += " [Image caption: " + turn["blip_caption"] + "]"
                turns[int(key[8:]), i] = line
                windows[tid] = {
                    (int(key[8:]), j) for j in range(max(i - 1, 0), min(i + 2, len(session)))
                }
        for q in sample["qa"]:
            if q["category"] != 5 or "answer" in q or not q.get("evidence"):
                continue
            swapped, n = names.subn(lambda m, a=a, b=b: b if m[0] == a else a, q["question"])
            if n != 1 or (swapped, tuple(q["evidence"])) not in standard:
                continue
            indices = set().union(*(windows[x] for x in q["evidence"]))
            prompts = sorted([swapped, q["question"]])
            memories = [turns[i] for i in sorted(indices)]
            # No category or benchmark question index in the case ID or display order.
            tag = hashlib.sha256(json.dumps([group, prompts, memories]).encode()).hexdigest()[:24]
            if tag in seen:
                raise ValueError("Duplicate speaker-swap pair")
            seen.add(tag)
            if int(tag[-1], 16) % 2:
                prompts.reverse()
            yield dict(
                id=tag,
                group=group,
                questions=prompts,
                memories=memories,
                verdict="pending",
                labels=[None, None],
            )


def export(rows, review):
    """Rebuild all inputs from source. Only the two decisions and verdict are editable."""
    by_id = {r["id"]: r for r in review}
    if len(by_id) != len(review) or set(by_id) != {r["id"] for r in rows}:
        raise ValueError("Review must contain each source pair exactly once")
    inputs, targets = [], []
    for row in rows:
        r = by_id[row["id"]]
        if r != dict(row, verdict=r["verdict"], labels=r["labels"]):
            raise ValueError("Source or question changed after review")
        if r["verdict"] in ("pending", "exclude"):
            continue
        labels = r["labels"]
        if r["verdict"] != "approve" or labels not in (
            ["supported", "unsupported"],
            ["unsupported", "supported"],
        ):
            raise ValueError("Approve only a manually verified contrast with both labels")
        memories = row["memories"]
        for i, q in enumerate(row["questions"]):
            uid = row["id"] + "-" + str(i)
            question = (
                "Do the excerpts establish an answer about the named person "
                "to the following question? " + q
            )
            inputs.append(
                dict(
                    id=uid,
                    group=row["group"],
                    question=question,
                    initial="",
                    memories=memories,
                    choices=["Supported", "Not supported"],
                )
            )
            targets.append(
                dict(id=uid, labels=[None] * len(memories) + [int(labels[i] == "unsupported")])
            )
    return inputs, targets


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--review", type=Path)
    args = p.parse_args()
    os.umask(0o077)
    rows = list(review_rows(json.loads(args.data.read_text(encoding="utf-8"))))
    if not rows:
        raise ValueError("No eligible speaker swaps")
    summary = dict(oracle_pairs=len(rows), by_group=Counter(r["group"] for r in rows))
    args.out.mkdir(parents=True, exist_ok=True)
    if args.review is None:
        dest = args.out / "review.jsonl"
        if dest.exists():
            raise FileExistsError("Preserve existing review and choose a new output directory")
        write_jsonl(dest, rows)
    else:
        review = [json.loads(s) for s in args.review.read_text(encoding="utf-8").splitlines()]
        inputs, targets = export(rows, review)
        if not inputs:
            raise ValueError("No approved pairs. Review both questions against the excerpts.")
        if any((args.out / f).exists() for f in ("inputs.jsonl", "targets.jsonl")):
            raise FileExistsError("Preserve previous export and choose a new output directory")
        write_jsonl(args.out / "inputs.jsonl", inputs)
        write_jsonl(args.out / "targets.jsonl", targets)
        summary.update(verdicts=Counter(r["verdict"] for r in review), exported=len(inputs))
    print(json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    main()
