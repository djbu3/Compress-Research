"""Commands are usable from the project folder without installing a CLI wrapper."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import statistics
import sys

from .config import atomic_json, code_identity, digest, endpoint_config, load_config, model_identity


def doctor(args):
    from .transport import ChatClient, EmbeddingClient, parse_json
    config = load_config(args.config)
    names = args.models or list(config["models"])
    checks = []
    failed = False
    for name in names:
        record = {"name": name, "request_attempted": False}
        try:
            endpoint = endpoint_config(config, name)
            record["identity"] = model_identity(config, name)
            # Explicitly resolve API key configuration without printing the value.
            _ = endpoint.api_key
            if args.live:
                record["request_attempted"] = True
                if name == config.get("embedder"):
                    vectors = EmbeddingClient(endpoint).embed(["memory connection check"])
                    record["embedding_shape"] = list(vectors.shape)
                else:
                    client = ChatClient(endpoint)
                    matches = [r for r in client.model_records() if r["id"] == endpoint.model_name]
                    if len(matches) != 1:
                        raise ValueError("Configured model is absent from the server model listing")
                    root = matches[0].get("root")
                    record["served_root_digest"] = digest(root) if root else None
                    response = client.chat([{"role": "user", "content": "Reply with the word READY."}])
                    record["nonempty_content"] = bool(response["content"].strip())
                    record["finish_reason"] = response["finish_reason"]
                    record["reported_model_matches"] = response["reported_model"] == endpoint.model_name
                    record["reasoning_present"] = response["reasoning_present"]
                    if config["models"][name].get("kind") == "gemma4b":
                        record["ready"] = response["content"].strip() == "READY"
                        check = client.chat([{"role": "user", "content":
                            'Return this exact JSON object: {"ready":true}'}], response_json=True)
                        record["structured_ready"] = parse_json(check["content"]) == {"ready": True}
                        if (not record["ready"] or not record["reported_model_matches"]
                                or check["reported_model"] != endpoint.model_name
                                or not record["structured_ready"] or response["reasoning_present"]
                                or check["reasoning_present"]):
                            raise ValueError("Gemma serving behavior requires review")
            record["status"] = "ok"
        except Exception as exc:
            record.update(status="error", error_type=type(exc).__name__)
            # Configuration messages are generated locally and contain env names only.
            if type(exc).__name__ == "ConfigurationError":
                record["error"] = str(exc)
            failed = True
        checks.append(record)
    print(json.dumps({"live_requested": args.live,
                      "live_requests": any(c["request_attempted"] for c in checks), "checks": checks,
                      "note": "Declared identity alone does not verify checkpoint weights."}, indent=2))
    return 2 if failed else 0


def prepare(args):
    from . import adapters
    source = Path(args.data)
    if args.format == "beam":
        # One pair of files, one source group. The probes never enter the writer.
        data = [json.loads((source / name).read_text()) for name in ("chat.json", "probes.json")]
        sessions, questions, report = adapters.beam(*data)
        source_hash = digest(data)
    else:
        raw = source.read_bytes()
        sessions, questions, report = getattr(adapters, args.format)(json.loads(raw))
        source_hash = __import__("hashlib").sha256(raw).hexdigest()
    out = Path(args.out)
    if out.exists() and any(out.iterdir()):
        raise ValueError("Prepare output exists; choose a fresh directory")
    atomic_json(out / "sessions.json", sessions)
    atomic_json(out / "questions.json", questions)
    atomic_json(out / "prepare_manifest.json", {"format": args.format,
                "source_sha256": source_hash,
                "questions_n": len(questions), "histories_n": len(sessions["histories"]), **report})
    print(json.dumps({"questions": len(questions), "histories": len(sessions["histories"]), "report": report}))
    return 0


def build_bank(args):
    from .transport import ChatClient
    from .writer import build_memory
    config = load_config(args.config)
    client = None if args.mode == "raw" else ChatClient(endpoint_config(config, args.model))
    sessions = json.loads(Path(args.sessions).read_text())
    out = Path(args.out)
    if out.exists() and any(out.iterdir()):
        raise ValueError("Bank output exists; choose a fresh directory")
    result = build_memory(sessions, client)
    if args.link:
        from .links import build_links
        result["reports"]["dialogue_links"] = "same-turn-caption-and-adjacent-turns-v1"
        for key, bank in result["banks"].items():
            result["banks"][key] = build_links(bank)
    from .data import _BANK_KEY
    for key, bank in result["banks"].items():
        if not _BANK_KEY.fullmatch(key):
            raise ValueError("History bank key is unsafe as a filename")
        atomic_json(out / f"{key}_bank.json", bank)
    report = result["reports"]
    report["mode"] = args.mode
    report["sessions_hash"] = digest(sessions)
    report["model"] = model_identity(config, args.model) if client else None
    atomic_json(out / "build_manifest.json", report)
    print(json.dumps({"banks": len(result["banks"]), "mode": args.mode,
                      "extraction_failures": len(report.get("extraction_failures", []))}))
    return 2 if report.get("extraction_failures") else 0


def split(args):
    from .data import load_questions, make_split, single_group_development
    if Path(args.out).exists():
        raise ValueError("Split file exists; do not overwrite a frozen split")
    questions = load_questions(args.questions)
    manifest = single_group_development(questions) if args.dev_only else make_split(
        questions, seed=args.seed, dev_fraction=args.dev_fraction, provenance=args.provenance)
    atomic_json(args.out, manifest)
    print(json.dumps({"dev": len(manifest["dev"]), "holdout": len(manifest["holdout"]),
                      "provenance": manifest["provenance"]}))
    return 0


def run(args):
    from .runner import run_experiment
    summary = run_experiment(load_config(args.config), args.questions, args.banks, args.out,
                             args.core, args.variant, args.reader, args.split, args.partition,
                             args.resume, args.baseline)
    print(json.dumps(summary, indent=2))
    return 0 if summary.get("evaluation_valid") else 2


def campaign(args):
    from .runner import run_experiment
    config = load_config(args.config)
    if args.repeats < 1:
        raise ValueError("repeats must be positive")
    if args.partition == "holdout" and not args.finalist:
        raise ValueError("Holdout is for one explicitly selected --finalist, not an adaptive sweep")
    cells = json.loads(Path(args.menu).read_text()) if args.menu else config.get("experiments", [])
    if args.finalist:
        cells = [cell for cell in cells if cell["id"] == args.finalist]
    if not cells:
        raise ValueError("No experiments selected")
    ids = [cell["id"] for cell in cells]
    if len(ids) != len(set(ids)) or any(not __import__("re").fullmatch(r"[A-Za-z0-9_-]+", x) for x in ids):
        raise ValueError("Experiment IDs must be unique safe names")
    out = Path(args.out)
    plan = {"config": config, "code_hash": code_identity(),
            "questions_sha256": __import__("hashlib").sha256(Path(args.questions).read_bytes()).hexdigest(),
            "split_sha256": __import__("hashlib").sha256(Path(args.split).read_bytes()).hexdigest(),
            "cells": cells, "partition": args.partition, "repeats": args.repeats}
    plan_path = out / "campaign_plan.json"
    if plan_path.exists():
        if not args.resume or json.loads(plan_path.read_text()) != plan:
            raise ValueError("Campaign plan changed or --resume missing; choose a fresh output")
    else:
        atomic_json(plan_path, plan)
    records = []
    for cell in cells:
        scores = []
        valid = True
        for repeat in range(args.repeats):
            run_dir = out / cell["id"] / f"repeat-{repeat + 1}"
            summary = run_experiment(config, args.questions, args.banks, run_dir,
                                     cell["core"], cell["variant"], cell.get("reader"),
                                     args.split, args.partition, args.resume,
                                     settings_override=cell.get("settings"))
            valid = valid and bool(summary["evaluation_valid"])
            scores.append(summary["operational_score"])
        records.append({"id": cell["id"], "core": cell["core"],
                        "reader": cell.get("reader", cell["core"]), "variant": cell["variant"],
                        "valid": valid, "repeat_scores": scores, "median": statistics.median(scores)})
        ranked = {reader: sorted((r for r in records if r["valid"] and r["reader"] == reader),
                                 key=lambda r: -r["median"])
                  for reader in sorted({r["reader"] for r in records})}
        best = {reader: runs[0]["id"] if runs else None for reader, runs in ranked.items()}
        atomic_json(out / "leaderboard.json", {"objective": "verified_answer_correctness",
                    "partition": args.partition, "runs": records, "ranked_by_reader": ranked,
                    "best_by_reader": best,
                    "scope": "This tested panel and protocol; no global-best or generalization claim"})
    print(json.dumps({"completed_cells": len(records), "best_by_reader": best}, indent=2))
    return 0 if all(r["valid"] for r in records) else 2


def compare(args):
    from .runner import check_stored_reader, read_rows
    from .metrics import paired_comparison
    candidate, baseline = Path(args.candidate), Path(args.baseline)
    cm = json.loads((candidate / "manifest.json").read_text())
    bm = json.loads((baseline / "manifest.json").read_text())
    check_stored_reader(cm)
    check_stored_reader(bm)
    for manifest in (cm, bm):
        if manifest.get("writer_failures") and manifest.get("variant") != "stored_campaign":
            raise ValueError("A partial memory build cannot establish a qualified comparison")
    for field in ("reader", "judge", "judge_protocol_hash", "questions_hash", "partition", "split_hash",
                  "planned_qids", "evaluation_targets"):
        if field not in cm or field not in bm or cm[field] != bm[field]:
            raise ValueError(f"Cannot pair runs with different {field}")
    def checked_rows(directory, manifest):
        records = read_rows(directory / "rows.jsonl")
        ids = [r["qid"] for r in records]
        if len(ids) != len(set(ids)):
            raise ValueError("Duplicate qids in comparison input")
        if set(ids) - set(manifest["planned_qids"]):
            raise ValueError("Unexpected qids in comparison input")
        return records
    br = {r["qid"]: r for r in checked_rows(baseline, bm)}
    rows = []
    for r in checked_rows(candidate, cm):
        row = dict(r)
        base = br.get(row["qid"])
        row["baseline_score"] = base.get("score") if base and base.get("status") == "ok" else None
        rows.append(row)
    summary = paired_comparison(rows, planned_n=len(cm["planned_qids"]))
    if args.out:
        atomic_json(args.out, summary)
    print(json.dumps(summary, indent=2))
    return 0 if summary.get("evaluation_valid", summary.get("valid", True)) else 2


def main(argv=None):
    p = argparse.ArgumentParser(description="Gemma 4B memory harness research")
    sub = p.add_subparsers(dest="command", required=True)
    d = sub.add_parser("doctor", help="Check configuration; --live probes selected endpoints")
    d.add_argument("--config", required=True); d.add_argument("--models", nargs="*")
    d.add_argument("--live", action="store_true"); d.set_defaults(func=doctor)
    a = sub.add_parser("prepare", help="Convert LoCoMo, LongMemEval or a BEAM chat/probes directory")
    a.add_argument("--format", choices=("locomo", "longmemeval", "beam"), required=True)
    a.add_argument("--data", required=True); a.add_argument("--out", required=True); a.set_defaults(func=prepare)
    b = sub.add_parser("build-bank", help="Build raw or Gemma-extracted memory from sessions")
    b.add_argument("--config", required=True); b.add_argument("--sessions", required=True)
    b.add_argument("--link", action="store_true", help="Store local dialogue links and report-time annotations")
    b.add_argument("--model", default="gemma4b_round1"); b.add_argument("--mode", choices=("raw", "extract"), default="extract")
    b.add_argument("--out", required=True); b.set_defaults(func=build_bank)
    s = sub.add_parser("split", help="Freeze a source-group split; retrospective by default")
    s.add_argument("--questions", required=True); s.add_argument("--out", required=True)
    s.add_argument("--dev-only", action="store_true", help="One connected group, retrospective development only")
    s.add_argument("--seed", type=int, default=42); s.add_argument("--dev-fraction", type=float, default=0.5)
    s.add_argument("--provenance", default="retrospective"); s.set_defaults(func=split)
    for name, fn in (("run", run), ("campaign", campaign)):
        r = sub.add_parser(name)
        r.add_argument("--config", required=True); r.add_argument("--questions", required=True)
        r.add_argument("--banks", required=True); r.add_argument("--out", required=True)
        r.add_argument("--split", required=name == "campaign")
        r.add_argument("--partition", choices=("all", "dev", "holdout"), default="dev" if name == "campaign" else "all")
        r.add_argument("--resume", action="store_true")
        if name == "run":
            r.add_argument("--core", default="gemma4b_round1")
            r.add_argument("--reader"); r.add_argument("--variant", default="brief")
            r.add_argument("--baseline", help="Existing matched-judge rows.jsonl")
        else:
            r.add_argument("--repeats", type=int, default=3)
            r.add_argument("--menu", help="Experiment array for an alternative bank protocol")
            r.add_argument("--finalist", help="Experiment ID frozen before holdout")
        r.set_defaults(func=fn)
    c = sub.add_parser("compare")
    c.add_argument("--candidate", required=True); c.add_argument("--baseline", required=True)
    c.add_argument("--out"); c.set_defaults(func=compare)
    args = p.parse_args(argv)
    try:
        code = args.func(args)
    except Exception as exc:
        print(json.dumps({"status": "error", "error_type": type(exc).__name__,
                          "message": str(exc) if isinstance(exc, (ValueError, FileNotFoundError)) else "See local traceback during development; provider bodies are not logged."}), file=sys.stderr)
        code = 2
    raise SystemExit(code)
