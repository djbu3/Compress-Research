"""A single-process CLI. Credentials stay in the existing private environment/file."""
from __future__ import annotations

import argparse
from dataclasses import replace
import json
from pathlib import Path
import sys

from .config import Config
from .demo import FixtureClient, MESSAGES, QUESTION
from .memory import Memory
from .transport import APIError, ChatClient, resolve_api_key


def _json(value):
    print(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False))


def load_config(path: str | None) -> Config:
    if path:
        with open(path, encoding="utf-8") as stream:
            return Config.from_dict(json.load(stream))
    return Config()


def _sessions(path):
    with open(path, encoding="utf-8") as stream:
        data = json.load(stream)
    if isinstance(data, dict) and set(data) == {"sessions"}:
        data = data["sessions"]
    if not isinstance(data, list):
        raise ValueError("Sessions file must be a JSON list or {sessions: [...]} object")
    for row in data:
        if not isinstance(row, dict):
            raise ValueError("Every session must be an object")
        turns = row.get("messages", row.get("turns"))
        if turns is None:
            raise ValueError("Session is missing messages/turns; a bank of derived items is not original dialogue")
        # Canonical mnemo sessions.json uses session + session_date + turns. Gold,
        # metadata, old facts, summaries and update cards are deliberately not imported.
        sid = row.get("session_id", row.get("session"))
        when = row.get("reported_at", row.get("session_date"))
        yield turns, sid, when


def parser():
    p = argparse.ArgumentParser(description="Mnemo Luna — source-linked conversation memory")
    p.add_argument("--config", help="JSON config, e.g. configs/openrouter.json")
    sub = p.add_subparsers(dest="command", required=True)
    doctor = sub.add_parser("doctor", help="Check role configuration; --live sends a synthetic readiness request")
    doctor.add_argument("--live", action="store_true")
    doctor.add_argument("--roles", nargs="+", choices=["extractor", "distiller", "reader"],
                        default=["extractor", "reader"])
    demo = sub.add_parser("demo", help="Run an invented example without touching the configured memory store")
    group = demo.add_mutually_exclusive_group(required=True)
    group.add_argument("--offline", action="store_true")
    group.add_argument("--live", action="store_true")
    demo.add_argument("--distill", action=argparse.BooleanOptionalAction, default=None)
    for name in ("ingest", "migrate"):
        command = sub.add_parser(name, help="Extract sessions" if name == "ingest" else "Import original legacy mnemo sessions")
        command.add_argument("--sessions", required=True)
        command.add_argument("--user", required=True)
        command.add_argument("--workers", type=int, default=1, help="Parallel writers for an ordered batch with explicit session IDs")
        if name == "ingest":
            command.add_argument("--retry-failed", action="store_true")
        else:
            command.add_argument("--extract", action="store_true", help="Use Luna to build the new schema; otherwise import raw only")
    for name in ("ask", "context"):
        command = sub.add_parser(name)
        command.add_argument("--user", required=True)
        command.add_argument("--question", required=True)
        command.add_argument("--as-of", help="Knowledge cutoff YYYY-MM-DD (based on report date)")
        command.add_argument("--statement-annotations", action=argparse.BooleanOptionalAction, default=None,
                             help="Display source-backed speech acts/qualifiers; disabling keeps the same source recovery")
        if name == "ask":
            command.add_argument("--distill", action=argparse.BooleanOptionalAction, default=None)
            command.add_argument("--include-evidence", action="store_true")
    export = sub.add_parser("export", help="Export source-linked sessions to a local JSON file")
    export.add_argument("--user", required=True)
    export.add_argument("--out", required=True)
    recovery = sub.add_parser("recover-pending", help="After stopping a crashed worker, mark its pending session as failed; sends no API call")
    recovery.add_argument("--user", required=True)
    recovery.add_argument("--session", required=True)
    comparison = sub.add_parser("compare", help="Paired annotation ablation using the same extracted and retrieved evidence")
    comparison.add_argument("--panel", required=True, help="Normalized source/question JSON panel")
    comparison.add_argument("--out", help="New private output directory; required unless --prepare-only")
    comparison.add_argument("--repeats", type=int, default=3)
    comparison.add_argument("--distill", action=argparse.BooleanOptionalAction, default=False,
                            help="Compare two-generation distill paths; default is one-reader direct paths")
    comparison.add_argument("--prepare-only", action="store_true", help="Validate and print run plan; no credentials or model calls")
    score = sub.add_parser("score", help="Summarize externally graded paired answers with fixed manifest denominators")
    score.add_argument("--run", required=True, help="Comparison output directory containing manifest.json and answers.jsonl")
    score.add_argument("--grades", required=True, help="Completed grades JSON using the frozen independent judge protocol")
    return p


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        cfg = load_config(args.config)
        if args.command == "compare":
            from .evaluation import comparison_plan, run_comparison
            panel = json.loads(Path(args.panel).read_text(encoding="utf-8"))
            if args.prepare_only:
                _json(comparison_plan(cfg, panel, repeats=args.repeats, distill=args.distill))
            else:
                if not args.out:
                    raise ValueError("compare requires --out for a new private run directory")
                _json(run_comparison(cfg, panel, args.out, repeats=args.repeats, distill=args.distill))
            return
        if args.command == "score":
            from .evaluation import compare_grades
            run = Path(args.run)
            manifest = json.loads((run / "manifest.json").read_text(encoding="utf-8"))
            with (run / "answers.jsonl").open(encoding="utf-8") as handle:
                rows = [json.loads(line) for line in handle if line.strip()]
            grades = json.loads(Path(args.grades).read_text(encoding="utf-8"))
            _json(compare_grades(rows, grades, manifest=manifest))
            return
        if args.command == "doctor":
            results = []
            failed = False
            for role in args.roles:
                model = getattr(cfg, role)
                row = {"role": role, "requested_model": model.model, "revision": model.revision}
                try:
                    resolve_api_key(model)
                    row["credentials_available"] = True
                    if args.live:
                        client = ChatClient()
                        out = client.complete(model, [{"role": "user", "content":
                            'Return only this JSON object: {"ready":true}'}], stage="doctor:" + role, json_mode=True)
                        if json.loads(out.text) != {"ready": True}:
                            raise APIError("Readiness response failed local validation")
                        row["receipt"] = out.receipt
                        row["live_ready"] = True
                except (APIError, ValueError) as exc:
                    row["error"] = str(exc) if isinstance(exc, APIError) else "Readiness JSON invalid"
                    failed = True
                results.append(row)
            _json({"live": args.live, "roles": results,
                   "note": "Alias receipts identify served API responses; no immutable weights verification is claimed."})
            if failed:
                raise SystemExit(1)
            return
        if args.command == "demo":
            cfg = replace(cfg, storage=replace(cfg.storage, path=":memory:"))
            if args.offline:
                cfg = replace(cfg, embeddings=replace(cfg.embeddings, enabled=False))
            with Memory(cfg, client=FixtureClient() if args.offline else None) as memory:
                ingest = memory.add(MESSAGES, "demo", "2026-12-15", "demo")
                if args.offline:
                    _json({"mode": "OFFLINE FIXTURE — no model was called", "ingestion": ingest,
                           "question": QUESTION, "context": memory.build_context(QUESTION, "demo"),
                           "expected_answer_for_this_invented_example": "Three notebooks on 2026-12-14."})
                else:
                    _json({"mode": "live_synthetic_smoke", "ingestion": ingest,
                           "result": memory.answer(QUESTION, "demo", distill=args.distill)})
            return
        with Memory(cfg) as memory:
            if args.command in ("ingest", "migrate"):
                results = []
                failures = 0
                if args.workers != 1:
                    if args.command == "migrate" and not args.extract:
                        raise ValueError("Parallelism requires extraction")
                    ordered = [{"session_id": sid, "reported_at": when, "messages": turns}
                               for turns, sid, when in _sessions(args.sessions)]
                    results = memory.add_many(ordered, args.user, workers=args.workers,
                                              retry_failed=getattr(args, "retry_failed", False))
                    failures = sum(r["status"] in ("failed", "raw") for r in results)
                    _json({"sessions": results, "failed": failures})
                    if failures:
                        raise SystemExit(1)
                    return
                for turns, sid, when in _sessions(args.sessions):
                    try:
                        if args.command == "migrate" and not args.extract:
                            result = memory.import_raw(turns, args.user, when, sid)
                        else:
                            result = memory.add(turns, args.user, when, sid,
                                                retry_failed=getattr(args, "retry_failed", False))
                        results.append(result)
                        failures += int(result.get("status") == "raw")
                    except Exception as exc:
                        failures += 1
                        # Avoid private source text in exception bodies.
                        results.append({"session": sid, "status": "failed", "error_type": type(exc).__name__})
                _json({"sessions": results, "failed": failures,
                       "note": "Failed sessions are retained as failures, not dropped from a denominator."})
                if failures:
                    raise SystemExit(1)
            elif args.command == "ask":
                result = memory.answer(args.question, args.user, args.distill, args.as_of,
                                       statement_annotations=args.statement_annotations)
                if not args.include_evidence:
                    for key in ("context", "reader_context"):
                        result.pop(key, None)
                _json(result)
            elif args.command == "context":
                print(memory.build_context(args.question, args.user, as_of=args.as_of,
                                           statement_annotations=args.statement_annotations))
            elif args.command == "export":
                path = Path(args.out).expanduser()
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(json.dumps(memory.store.sessions(args.user), ensure_ascii=False, indent=2), encoding="utf-8")
                _json({"exported": str(path)})
            elif args.command == "recover-pending":
                memory.store.recover_pending(args.user, args.session)
                _json({"session": args.session, "status": "failed", "http_requests": 0,
                       "next": "ingest the same source with --retry-failed after the old worker has stopped"})
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"{type(exc).__name__}: {exc}", file=sys.stderr)
        raise SystemExit(1) from None
