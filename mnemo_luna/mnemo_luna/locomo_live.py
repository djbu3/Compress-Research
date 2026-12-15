"""Resumable, private LoCoMo experiment. A real call requires explicit --live."""
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, replace
from hashlib import sha256
import json
import os
from pathlib import Path
from statistics import median

import numpy as np

from .config import Config, PipelineConfig, StorageConfig
from .embeddings import CachedEmbedder
from .evaluation import _model_identity, _public_config
from .locomo import load_locomo
from .memory import Memory, DistillationError
from .retrieval import retrieve
from .store import Store
from .transport import APIError, ChatClient, Completion, digest, resolve_api_key

JUDGE_FILE = Path(__file__).with_name("mem0_from_handoff.txt")
SPANS = PipelineConfig(partial_validation=True, span_sources=True)
HISTORY = replace(SPANS, history="retrieve")
ARMS = {
    "strict": PipelineConfig(),
    "lexical": PipelineConfig(lexical=True),
    "recovery": PipelineConfig(partial_validation=True),
    "spans": SPANS,
    "compiled": replace(SPANS, compiler=True),
    "previous": replace(SPANS, history="previous"),
    "retrieved": HISTORY,
    "hybrid": replace(HISTORY, compiler=True),
    "no_history": None,
    "no_lexical": None,
    "no_compiler": None,
    "complete": None,  # the actual configured pipeline
}


def pipeline_for(arm, config):
    if arm in {"no_history", "no_lexical", "no_compiler"}:
        flag = arm.removeprefix("no_")
        return replace(config.pipeline, **{flag: "off" if flag == "history" else False})
    return ARMS[arm] or config.pipeline


def plan(histories, config, arms, repeats, judge, template):
    if (len(set(arms)) != len(arms) or len(arms) < 2 or not set(arms) <= ARMS.keys()
            or type(repeats) is not int or repeats < 1):
        raise ValueError("Select two or more distinct arms and positive repeats")
    if any("{" + name + "}" not in template for name in ("question", "gold_answer", "generated_answer")):
        raise ValueError("Judge template lacks required fields")
    template.format(question="q", gold_answer="g", generated_answer="a")
    pipelines = {a: asdict(pipeline_for(a, config)) for a in arms}
    if len({digest(p) for p in pipelines.values()}) != len(arms):
        raise ValueError("Two requested arms have identical configuration")
    questions = [q["qid"] for h in histories for q in h["questions"]]
    if not questions or len(set(questions)) != len(questions):
        raise ValueError("Empty or duplicate question IDs")
    writers = {(v["span_sources"], v["history"], v["history_k"]) for v in pipelines.values()}
    sessions = sum(len(h["sessions"]) for h in histories)
    return {"protocol": "locomo-v03", "data_sha256": digest(histories),
            "code_sha256": digest({p.name: sha256(p.read_bytes()).hexdigest()
                                  for p in Path(__file__).parent.glob("*.py")}),
            "judge_template_sha256": sha256(template.encode()).hexdigest(),
            "judge": _model_identity(judge), "models": _public_config(config),
            "distill": config.use_distill, "statement_annotations": config.statement_annotations,
            "histories": len(histories), "sessions": sessions, "questions": len(questions),
            "arms": list(arms), "pipelines": pipelines, "repeats": repeats,
            "writer_request_upper_bound": len(writers) * sessions,
            "planned_answer_rows": len(questions) * repeats * len(arms),
            "grade_rule": "same prompt, independent call, identical answers share a grade per question and repeat",
            "control": arms[0], "failures": "invalid generations/grades score zero and remain visible"}


class Journal:
    """Local response archive. Identical writer requests can be revalidated with both policies.

    The live store's validated cache and this private research journal are distinct.
    A crash after the remote call and before the local commit cannot guarantee exactly-once delivery.
    """
    def __init__(self, store, namespace, factory):
        self.store, self.namespace, self.client = store, namespace, factory()
        self.receipts = []

    def complete(self, cfg, messages, *, stage, json_mode=False):
        key = digest([self.namespace, stage, cfg.identity(), messages, json_mode])
        record = self.store.cache_get("responses", key)
        if record is not None:
            if digest(record["text"]) != record["sha256"]:
                raise RuntimeError("Damaged local response record")
            receipt = {**record["receipt"], "http_requests": 0, "replayed": True}
            self.receipts.append(receipt)
            if record["text"] is None:
                raise APIError("Previously recorded API failure")
            return Completion(record["text"], receipt)
        try:
            answer = self.client.complete(cfg, messages, stage=stage, json_mode=json_mode)
            text, receipt = answer.text, answer.receipt
        except APIError:
            receipt = self.client.receipts[-1]
            text = None
        self.receipts.append(receipt)
        self.store.cache_put("responses", key, {"text": text, "sha256": digest(text),
                                               "request": messages, "receipt": dict(receipt)})
        if text is None:
            raise APIError("Recorded API failure")
        return Completion(text, receipt)


class _Vectors:
    """Avoid decoding the same dense index from SQLite for every question."""
    def __init__(self, encoder):
        self.encoder = encoder
        self.documents = None
        self.matrix = None

    def embed(self, texts):
        if self.documents == texts:
            return self.matrix
        if len(texts) == 1:
            return self.encoder.embed(texts)
        self.documents = list(texts)
        self.matrix = np.asarray(self.encoder.embed(texts), dtype=float)
        return self.matrix


def _write(path, obj):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n",
                    encoding="utf-8")
    temp.replace(path)


def _answer(config, source, request, uid, journal, identity, factory):
    client = Journal(journal, identity, factory)
    with Memory(config, client=client) as memory:
        try:
            answer = memory.answer_bundle(request, source, uid)
            return {"answer": answer["answer"], "status": "ok",
                    "distillation": answer.get("distillation_status", "no_sources"),
                    "citation_status": answer["citation_status"], "receipts": answer["receipts"]}
        except (DistillationError, APIError) as error:
            return {"answer": None, "status": type(error).__name__, "receipts": client.receipts}


def _grade(candidates, question, judge, template, journal, factory):
    # Evaluator-only boundary. This is the first use of a gold answer.
    grades = {}
    for row in candidates:
        predicted = row["answer"]
        if predicted is None:
            row["grade"] = "NO_ANSWER"
            continue
        key = (row["repeat"], predicted)
        if key not in grades:
            body = template.format(question=question["question"], gold_answer=question["gold"],
                                   generated_answer=predicted)
            client = Journal(journal, [row["qid"], row["repeat"], "grade"], factory)
            try:
                output = client.complete(judge, [{"role": "user", "content": body}],
                                         stage="judge", json_mode=True)
                result = json.loads(output.text)
                label = result.get("label") if isinstance(result, dict) else None
                label = label.strip().upper() if isinstance(label, str) else None
                grade = label if label in ("CORRECT", "WRONG") else "INVALID"
            except (APIError, ValueError):
                grade = "INVALID"
            grades[key] = (grade, client.receipts)
        row["grade"], row["judge_receipts"] = grades[key]


def summarize(rows, manifest, histories):
    qids = {q["qid"]: (h["user_id"], q["category"]) for h in histories for q in h["questions"]}
    arms, repeats = manifest["arms"], manifest["repeats"]
    pairs = {(r["qid"], r["repeat"], r["arm"]): r for r in rows}
    if (len(pairs) != len(rows) or len(rows) != manifest["planned_answer_rows"]
            or set(pairs) != {(q, i, a) for q in qids for i in range(repeats) for a in arms}):
        raise ValueError("Missing or duplicate LoCoMo rows")
    def scores(keys):
        results = {}
        matched = {}
        for arm in arms:
            trials = []
            for i in range(repeats):
                changes = Counter()
                for q in keys:
                    base = pairs[q, i, arms[0]]["grade"] == "CORRECT"
                    row = pairs[q, i, arm]
                    value = row["grade"] == "CORRECT"
                    changes.update(correct=int(value), fixes=int(value and not base),
                                   losses=int(base and not value), invalid_grades=int(row["grade"] == "INVALID"),
                                   answer_failures=int(row["status"] != "ok"),
                                   invalid_brief_direct=int(row.get("distillation") == "invalid_brief_direct"))
                trials.append({**changes, "accuracy": changes["correct"] / len(keys)})
            results[arm] = {"per_repeat": trials, "median_accuracy": median(x["accuracy"] for x in trials),
                            "median_paired_delta": median((x["fixes"]-x["losses"])/len(keys) for x in trials)}
        for idx, control in enumerate(arms):
            for candidate in arms[idx + 1:]:
                trials = []
                for i in range(repeats):
                    changes = [int(pairs[q, i, candidate]["grade"] == "CORRECT")
                               - int(pairs[q, i, control]["grade"] == "CORRECT") for q in keys]
                    trials.append({"fixes": changes.count(1), "losses": changes.count(-1),
                                   "delta": sum(changes) / len(keys)})
                matched[f"{candidate}_vs_{control}"] = {
                    "per_repeat": trials, "median_delta": median(t["delta"] for t in trials)}
        return {"questions": len(keys), "results": results, "matched": matched}
    return {"overall": scores(qids),
            "by_history": {u: scores([k for k, v in qids.items() if v[0] == u])
                           for u in sorted({v[0] for v in qids.values()})},
            "by_category": {str(c): scores([k for k, v in qids.items() if v[1] == c])
                            for c in sorted({v[1] for v in qids.values()})}}


def run(histories, config, arms, repeats, judge, template, destination, workers=8, *, factory=ChatClient):
    manifest = plan(histories, config, arms, repeats, judge, template)
    if type(workers) is not int or workers < 1:
        raise ValueError("workers must be positive")
    root = Path(destination)
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    manifest_path = root / "manifest.json"
    if manifest_path.exists():
        if json.loads(manifest_path.read_text(encoding="utf-8")) != manifest:
            raise ValueError("Manifest changed. A separate run directory is required.")
    elif any(root.iterdir()):
        raise ValueError("Use a fresh output directory")
    else:
        _write(manifest_path, manifest)
    store = Store(str(root / "private.sqlite3"))
    rows = []
    counts = {}
    try:
        for h in histories:
            uid = h["user_id"]
            counts[uid] = {}
            cfgs, banks, vectors = {}, {}, {}
            for arm in arms:
                cfg = replace(config, storage=StorageConfig(":memory:"),
                              pipeline=pipeline_for(arm, config))
                cfgs[arm] = cfg
                encoder = CachedEmbedder(cfg.embeddings, store) if cfg.embeddings.enabled else None
                def writer():
                    return Journal(store, ["writer", uid], factory)
                with Memory(cfg, embedder=encoder) as memory:
                    writes = memory.add_many(h["sessions"], uid, workers=workers, client_factory=writer)
                    if writes and all(w.get("error_type") == "APIError" for w in writes):
                        raise APIError(f"No successful writer completions for {uid} / {arm}. "
                                       "Inspect private receipts before running a new attempt.")
                    sessions = memory.store.sessions(uid)
                    store.cache_put("banks", digest([arm, uid]), sessions)
                    banks[arm] = sessions
                    stats = Counter(s.get("recovery", {}).get("status", s["extraction_status"])
                                    for s in sessions)
                    counts[uid][arm] = {"sessions": len(sessions), "statuses": dict(stats),
                                        "facts": sum(len(s["facts"]) for s in sessions),
                                        "api_failures": sum(w.get("error_type") == "APIError" for w in writes),
                                        "rejected_facts": sum(s.get("recovery",{}).get("facts_rejected",0)
                                                              for s in sessions),
                                        "raw_only": sum(s["extraction_status"] != "ready" for s in sessions)}
                vectors[arm] = _Vectors(encoder) if encoder else None
            # Retrieve from the completed bank once per arm and question. No grade or
            # answer fields enter retrieval. Each thread receives only its own question.
            def pairs(q):
                qid = q["qid"]
                sequence = list(arms)
                if int(digest(qid)[0], 16) % 2:
                    sequence.reverse()
                outputs = []
                bundles = {}
                for arm in sequence:
                    cfg = cfgs[arm]
                    b = retrieve(banks[arm], q["question"], embedder=vectors[arm],
                                 compiler=cfg.pipeline.compiler, lexical=cfg.pipeline.lexical, **asdict(cfg.retrieval))
                    b["user_id"] = uid
                    bundles[arm] = b
                    store.cache_put("evidence", digest([qid, arm]), b)
                for i in range(repeats):
                    for arm in sequence if i % 2 == 0 else reversed(sequence):
                        result = _answer(cfgs[arm], bundles[arm], q["question"], uid,
                                         store, [qid, i, arm], factory)
                        outputs.append({"qid": qid, "repeat": i, "arm": arm, **result,
                                        "evidence_sha256": digest(bundles[arm])})
                _grade(outputs, q, judge, template, store, factory)
                store.cache_put("rows", qid, outputs)
                return outputs

            # Materialize dense document matrices once, before concurrent query reads.
            if config.embeddings.enabled:
                from .retrieval import build_items
                for arm in arms:
                    items = build_items(banks[arm], compiler=cfgs[arm].pipeline.compiler)
                    vectors[arm].embed([item["text"] for item in items])
                    vectors[arm].encoder.embed([q["question"] for q in h["questions"]])
            with ThreadPoolExecutor(max_workers=workers) as pool:
                for block in pool.map(pairs, h["questions"]):
                    rows.extend(block)
            _write(root / "progress.json", {"histories": len(counts), "rows": len(rows), "writers": counts})
        report = summarize(rows, manifest, histories)
        report.update(writers=counts, planned_rows=manifest["planned_answer_rows"],
                      degraded=any(r["grade"] in {"INVALID", "NO_ANSWER"} or
                                   r.get("distillation") == "invalid_brief_direct" for r in rows)
                      or any(s["raw_only"] or s["statuses"].get("partial")
                             for hist in counts.values() for s in hist.values()))
        _write(root / "summary.json", report)
        _write(root / "answers.json", rows)
        return report
    finally:
        store.close()


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path, required=True)
    p.add_argument("--split", default="dev", help="dev, reserved, all, or conv-30 etc.")
    p.add_argument("--config", type=Path, default=Path("configs/compiler.json"))
    p.add_argument("--out", type=Path, default=Path("data/locomo-v03"))
    p.add_argument("--arms", nargs="+", choices=sorted(ARMS), default=["strict","complete"])
    p.add_argument("--workers", type=int, default=8)
    p.add_argument("--repeats", type=int, default=3)
    p.add_argument("--judge", default="openai/gpt-4o-mini")
    p.add_argument("--judge-template", type=Path, default=JUDGE_FILE)
    p.add_argument("--live", action="store_true", help="Send dataset to configured endpoints and incur usage")
    args = p.parse_args(argv)
    data = load_locomo(args.data, args.split)
    cfg = Config.from_dict(json.loads(args.config.read_text(encoding="utf-8")))
    judge = replace(cfg.reader, model=args.judge, expected_returned_models=[],
                    temperature=0.0 if args.judge == "openai/gpt-4o-mini" else None,
                    request_options={})
    template = args.judge_template.read_text(encoding="utf-8")
    options = (data, cfg, args.arms, args.repeats, judge, template)
    if not args.live:
        print(json.dumps(plan(*options), indent=2))
        return
    os.umask(0o077)
    try:
        for role in [cfg.extractor, cfg.reader, judge, *([cfg.distiller] if cfg.use_distill else []),
                     *([cfg.embeddings] if cfg.embeddings.enabled else [])]:
            resolve_api_key(role)
    except APIError as exc:
        p.error(str(exc))
    result = run(*options, args.out, args.workers)
    print(json.dumps(result["overall"], indent=2))


if __name__ == "__main__":
    main()
