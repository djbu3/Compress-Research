"""Check a free-response trace and plan Mem0 grading. Only --live contacts OpenRouter."""

from __future__ import annotations

import argparse
import json
import os
from collections import Counter
from pathlib import Path

from mnemo_luna.config import ModelConfig
from mnemo_luna.transport import APIError, ChatClient, resolve_api_key

from .io_utils import bind, digest, inputs, records, sha, write_json, write_jsonl

TEMPLATE_SHA = "44fb3d8f7a1f37b2430772cf90518a32172e4056b7a0dec085402763fd179b9f"
MODEL = "openai/gpt-4o-mini"
CFG = ModelConfig(model=MODEL, temperature=0.0, expected_returned_models=[MODEL])


def _plan(data, traces, template):
    if sha(template) != TEMPLATE_SHA:
        raise ValueError("Supply the original Mem0 judge template matching the pinned SHA-256")
    prompt = template.read_bytes().decode("utf-8")
    manifest = json.loads((traces / "manifest.json").read_text())
    complete = json.loads((traces / "complete.json").read_text())
    pred_path = traces / "predictions.jsonl"
    source, target = data / "inputs.jsonl", data / "targets.jsonl"
    rows = inputs(source)
    gold = {r["id"]: r["gold"] for r in records(target)}
    answers = {r["id"]: r["predictions"] for r in records(pred_path)}
    ids = {r["id"] for r in rows}
    if (
        manifest["mode"] != "free"
        or rows[0]["choices"]
        or manifest["rows"] != len(rows)
        or manifest["inputs"] != sha(source)
        or complete["manifest"] != digest(manifest)
        or complete["predictions"] != sha(pred_path)
        or not ids == set(gold) == set(answers) == set(complete["rows"])
    ):
        raise ValueError("Mismatched free-response traces, inputs or references")
    jobs, plan, incomplete = {}, {}, 0
    for case in rows:
        key = case["id"]
        if (
            len(answers[key]) != len(case["memories"]) + 1
            or not isinstance(gold[key], str)
            or not gold[key].strip()
        ):
            raise ValueError("Each question needs a reference and one answer per prefix")
        plan[key] = []
        for pred in answers[key]:
            if pred["status"] in ("length", "empty"):
                plan[key].append((None, pred["status"]))
                incomplete += 1
                continue
            if (
                pred["status"] != "ok"
                or not isinstance(pred["text"], str)
                or not pred["text"].strip()
            ):
                raise ValueError("Malformed free response")
            body = prompt.format(
                question=case["question"], gold_answer=gold[key], generated_answer=pred["text"]
            )
            signature = digest([key, body])
            jobs[signature] = body
            plan[key].append((signature, "ok"))
    if complete["failures"] != incomplete:
        raise ValueError("Incomplete response count mismatch")
    return jobs, plan


def _judge(body):
    client = ChatClient()
    try:
        reply = client.complete(
            CFG, [{"role": "user", "content": body}], stage="judge", json_mode=True
        )
    except APIError:
        return {"status": "judge_api_error", "correct": 0}
    try:
        label = json.loads(reply.text)["label"].strip().upper()
    except (TypeError, ValueError, KeyError, AttributeError):
        label = None
    return {
        "status": "ok" if label in ("CORRECT", "WRONG") else "judge_invalid",
        "correct": int(label == "CORRECT"),
        "receipt": reply.receipt,
    }


def grade(data, traces, template, out, *, live=False):
    jobs, plan = _plan(data, traces, template)
    summary = {
        "questions": len(plan),
        "prefixes": sum(map(len, plan.values())),
        "distinct_judge_requests": len(jobs),
        "live": live,
    }
    if not live:
        return summary
    trace_sha = sha(traces / "complete.json")
    identity = dict(
        trace_sha=trace_sha,
        template=TEMPLATE_SHA,
        judge=CFG.identity(),
        targets=sha(data / "targets.jsonl"),
        code=sha(__file__),
    )
    bind(out / "manifest.json", identity)
    results, new_calls = {}, 0
    for key, body in jobs.items():
        path = out / "cache" / (key + ".json")
        if not path.exists():
            if not new_calls:
                resolve_api_key(CFG)  # fail before writing any failed rows for absent credentials
            result = _judge(body)
            write_json(path, {"key": key, "result": result, "digest": digest([key, result])})
            new_calls += 1
        saved = json.loads(path.read_text())
        if saved["key"] != key or saved["digest"] != digest([key, saved["result"]]):
            raise ValueError("Damaged grade checkpoint")
        results[key] = saved["result"]
    grades, statuses = [], Counter()
    for uid, prefixes in plan.items():
        values = [results[k] if k else {"correct": 0, "status": reason} for k, reason in prefixes]
        row = dict(
            id=uid,
            correct=[v["correct"] for v in values],
            status=[v["status"] for v in values],
            trace_sha=trace_sha,
        )
        statuses.update(row["status"])
        grades.append(row)
    write_jsonl(out / "grades.jsonl", grades)
    return dict(
        summary,
        new_calls=new_calls,
        statuses=dict(statuses),
        failures=summary["prefixes"] - statuses["ok"],
    )


def main():
    os.umask(0o077)
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("data", "traces", "template", "out"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument(
        "--live",
        action="store_true",
        help="Send question, reference and answer to OpenRouter. Charges may apply.",
    )
    args = p.parse_args()
    print(json.dumps(grade(args.data, args.traces, args.template, args.out, live=args.live)))


if __name__ == "__main__":
    main()
