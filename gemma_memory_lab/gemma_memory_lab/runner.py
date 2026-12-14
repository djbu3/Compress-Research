"""Resumable experiment execution with exact run identities and full denominators."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import math
from pathlib import Path
import re
import time

from .config import (atomic_json, code_identity, digest, endpoint_config,
                     model_identity, require_independent_judge)
from .data import load_bank, load_questions, public_question
from .judging import judge_answer, load_protocol
from .metrics import summarize
from .pipeline import Pipeline, VARIANTS
from .retrieval import LEXICAL_MODES, Retriever
from .transport import ChatClient, EmbeddingClient


def select_questions(questions, split_path=None, partition="all"):
    if partition == "all":
        return questions
    if not split_path:
        raise ValueError("A frozen split is required for dev/holdout")
    split = json.loads(Path(split_path).read_text())
    def part_ids(part):
        ids = split.get(part, split.get("partitions", {}).get(part))
        if isinstance(ids, dict):
            ids = ids.get("qids")
        if not isinstance(ids, list) or len(ids) != len(set(ids)):
            raise ValueError(f"Split lacks a unique {part} qid list")
        return ids
    dev_ids, holdout_ids = part_ids("dev"), part_ids("holdout")
    if set(dev_ids) & set(holdout_ids):
        raise ValueError("Development and holdout qids overlap")
    group_by_qid = {q["qid"]: q.get("group_id") or q["bank_key"] for q in questions}
    if (set(dev_ids) | set(holdout_ids)) - set(group_by_qid):
        raise ValueError("Frozen split includes unknown qids")
    if set(dev_ids) | set(holdout_ids) != set(group_by_qid):
        raise ValueError("Frozen split omits planned questions")
    if {group_by_qid[qid] for qid in dev_ids} & {group_by_qid[qid] for qid in holdout_ids}:
        raise ValueError("Development and holdout source groups overlap")
    if split.get("data_sha256") and split["data_sha256"] != digest(sorted(questions, key=lambda q: q["qid"])):
        raise ValueError("Question data changed after the split was frozen")
    if split.get("question_groups") and any(split["question_groups"].get(qid) != group
                                            for qid, group in group_by_qid.items()):
        raise ValueError("Question source groups changed after split freezing")
    if split.get("manifest_sha256"):
        unsigned = {k: v for k, v in split.items() if k != "manifest_sha256"}
        if digest(unsigned) != split["manifest_sha256"]:
            raise ValueError("Split manifest checksum mismatch")
    # Accept this kit's frozen format or explicit {dev:[qid], holdout:[qid]}.
    ids = split.get(partition)
    if ids is None:
        ids = split.get("partitions", {}).get(partition)
    if isinstance(ids, dict):
        ids = ids.get("qids")
    if not isinstance(ids, list):
        raise ValueError(f"Split lacks explicit {partition} qid list")
    known = {q["qid"] for q in questions}
    if set(ids) - known:
        raise ValueError("Split includes qids absent from the question file")
    selected = [q for q in questions if q["qid"] in set(ids)]
    if not selected:
        raise ValueError("Selected partition is empty")
    return selected


def evaluation_target(q):
    return digest({k: q.get(k) for k in ("qid", "question", "gold", "answer", "rubric",
                                       "question_date", "bank_key", "group_id")})


def read_rows(path):
    rows = []
    for line in Path(path).read_text().splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def check_stored_reader(manifest):
    """A CLI --reader value does not identify who wrote a stored answer."""
    if manifest.get("variant") == "stored_campaign":
        history = manifest.get("stored_generation") or {}
        reader = manifest["reader"]["endpoint"]
        if (history.get("reader_model") != reader["model"]
                or history.get("reader_revision") != reader["revision"]
                or not re.fullmatch("[a-f0-9]{64}", str(history.get("source_manifest_sha256")))):
            raise ValueError("Pairing stored answers requires the historical reader and source manifest receipt")


def run_experiment(config, questions_path, banks_dir, out_dir, core_name,
                   variant, reader_name=None, split_path=None, partition="all",
                   resume=False, baseline_path=None, settings_override=None):
    reader_name = reader_name or core_name
    judge_name = config["judge"]
    require_independent_judge(config, core_name, reader_name, judge_name)
    if config["models"][core_name].get("kind") != "gemma4b":
        raise ValueError("Primary core must be registered as gemma4b")
    if variant not in (*VARIANTS, "stored_campaign"):
        raise ValueError("Unknown variant")
    all_questions = load_questions(questions_path)
    questions = select_questions(all_questions, split_path, partition)
    settings = {**config.get("harness", {}), **(settings_override or {})}
    protocol = load_protocol(config)
    mode = settings.get("retrieval", "dense")
    embedding_name = config.get("embedder") if mode not in LEXICAL_MODES else None
    if mode not in LEXICAL_MODES and not embedding_name:
        raise ValueError("Dense/RRF retrieval requires an embedding model")
    for name in {core_name, reader_name, judge_name, embedding_name} - {None}:
        endpoint = endpoint_config(config, name)
        if endpoint.revision.strip().casefold() == "unverified":
            raise ValueError(f"Pin {name} before scoring")
        if config["models"][name].get("kind") == "gemma4b" and "31b" in endpoint.model_name.lower():
            raise ValueError("A 31B endpoint cannot serve as the Gemma 4B candidate")
    bank_hashes = {}
    for key in sorted({q["bank_key"] for q in questions}):
        bank = load_bank(banks_dir, key)
        if settings.get("expand_dialogue") and bank and not any(
                "dialogue_links" in it["metadata"] for it in bank):
            raise ValueError("Dialogue expansion requires a --link bank")
        bank_hashes[key] = digest(bank)
    evaluation_targets = {q["qid"]: evaluation_target(q) for q in questions}
    baseline = {}
    baseline_manifest = None
    reader_identity = model_identity(config, reader_name)
    if baseline_path:
        baseline_path = Path(baseline_path)
        baseline_manifest = json.loads((baseline_path.parent / "manifest.json").read_text())
        check_stored_reader(baseline_manifest)
        if baseline_manifest.get("writer_failures") and baseline_manifest.get("variant") != "stored_campaign":
            raise ValueError("Baseline uses a partial memory build")
        if baseline_manifest.get("judge_protocol_hash") != protocol["hash"] or baseline_manifest.get("judge") != model_identity(config, judge_name):
            raise ValueError("Baseline uses a different judge model or protocol")
        if baseline_manifest.get("reader") != reader_identity:
            raise ValueError("Baseline reader condition differs")
        if baseline_manifest.get("planned_qids") != [q["qid"] for q in questions]:
            raise ValueError("Baseline planned questions differ")
        for row in read_rows(baseline_path):
            if row["qid"] in baseline:
                raise ValueError("Duplicate baseline qid")
            baseline[row["qid"]] = row
        if {q["qid"] for q in questions} != set(baseline):
            raise ValueError("Baseline must cover exactly the planned questions")
        for q in questions:
            base = baseline[q["qid"]]
            if baseline_manifest.get("evaluation_targets", {}).get(q["qid"]) != evaluation_targets[q["qid"]]:
                raise ValueError("Baseline evaluation target changed or lacks a pinned target digest")
            score = base.get("score")
            if (base.get("status") != "ok" or isinstance(score, bool)
                    or not isinstance(score, (int, float)) or not math.isfinite(score) or not 0 <= score <= 1):
                raise ValueError("Baseline contains an invalid or incomplete judgment")
    producer = Path(banks_dir) / "build_manifest.json"
    failed_banks = []
    if producer.exists():
        writer_report = json.loads(producer.read_bytes())
        failed_banks = sorted(key for key in bank_hashes if
                              writer_report.get("histories", {}).get(key, {}).get("extraction_failures"))
    manifest = {
        "schema_version": 1, "code_hash": code_identity(), "objective": "verified_answer_correctness",
        "core": model_identity(config, core_name), "reader": reader_identity,
        "stored_generation": config.get("stored_generation") if variant == "stored_campaign" else None,
        "bank_build_manifest_sha256": hashlib.sha256(producer.read_bytes()).hexdigest() if producer.exists() else None,
        "writer_failures": failed_banks,
        "judge": model_identity(config, judge_name), "judge_protocol_hash": protocol["hash"],
        "judge_protocol": protocol["name"], "variant": variant, "settings": settings,
        "embedder": model_identity(config, embedding_name) if embedding_name else None,
        "questions_hash": digest(questions), "planned_qids": [q["qid"] for q in questions],
        "evaluation_targets": evaluation_targets,
        "banks": bank_hashes, "partition": partition,
        "split_hash": hashlib.sha256(Path(split_path).read_bytes()).hexdigest() if split_path else None,
        "evaluation_provenance": config.get("evaluation_provenance", "retrospective"),
        "baseline_manifest_hash": digest(baseline_manifest) if baseline_manifest else None,
        "baseline_rows_hash": digest(baseline) if baseline else None,
    }
    out = Path(out_dir)
    manifest_path = out / "manifest.json"
    rows_path = out / "rows.jsonl"
    if out.exists() and any(out.iterdir()):
        if not resume:
            raise ValueError("Output exists; choose a fresh directory or explicit --resume")
        if not manifest_path.exists() or json.loads(manifest_path.read_text()) != manifest:
            raise ValueError("Resume identity mismatch; use a fresh output directory")
    else:
        out.mkdir(parents=True, exist_ok=True)
        atomic_json(manifest_path, manifest)
    done = read_rows(rows_path) if rows_path.exists() else []
    done_ids = [row["qid"] for row in done]
    if len(done_ids) != len(set(done_ids)) or set(done_ids) - set(manifest["planned_qids"]):
        raise ValueError("Resume output has duplicate or unexpected qids")
    todo = [q for q in questions if q["qid"] not in set(done_ids)]
    cache_dir = config.get("cache_dir", "cache")

    def process(q):
        started = time.time()
        row = {"qid": q["qid"], "bank_key": q["bank_key"],
               "group_id": q.get("group_id") or q["bank_key"],
               "question_type": q.get("question_type"), "status": "error", "score": None,
               "question": q["question"]}
        stage = "inference"
        pipeline = None
        try:
            if variant == "stored_campaign":
                answer = q.get("campaign_answer")
                if not isinstance(answer, str) or not answer.strip():
                    raise ValueError("Stored campaign answer is missing")
                result = {"answer": answer, "trace": {"source": "stored_campaign_answer",
                                                      "generation_model": "historical; see source manifest"}}
            else:
                bank = load_bank(banks_dir, q["bank_key"])
                embedder = (EmbeddingClient(endpoint_config(config, embedding_name))
                            if mode not in LEXICAL_MODES else None)
                retriever = Retriever(bank, embedder=embedder, cache_dir=cache_dir, mode=mode)
                pipeline = Pipeline(ChatClient(endpoint_config(config, core_name)),
                                    ChatClient(endpoint_config(config, reader_name)), retriever, bank, settings)
                result = pipeline.run(public_question(q), variant)
                result["trace"]["retrieval_identity"] = retriever.identity()
            row.update(result)
            stage = "judge"
            judged = judge_answer(ChatClient(endpoint_config(config, judge_name)), q, row["answer"], protocol)
            row.update({"status": "ok", "score": judged["score"], "judgment": judged})
            if baseline:
                base = baseline[q["qid"]]
                if base.get("status") != "ok" or base.get("score") is None:
                    raise ValueError("Baseline row has no valid judgment")
                if base.get("question") != q["question"]:
                    raise ValueError("Baseline question text changed")
                row["baseline_score"] = base["score"]
        except Exception as exc:
            if pipeline is not None and hasattr(pipeline, "trace"):
                row.setdefault("trace", pipeline.trace)
            row["status"] = "judge_error" if stage == "judge" else "error"
            row["score"] = None
            # Exception class is safe; provider error bodies or secrets are not persisted.
            row["error_type"] = type(exc).__name__
            if type(exc) is ValueError:
                row["error"] = str(exc)[:300]
        row["elapsed_seconds"] = time.time() - started
        return row

    workers = int(config.get("workers", 4))
    if workers < 1:
        raise ValueError("workers must be positive")
    with rows_path.open("a", encoding="utf-8") as fh, ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(process, q): q["qid"] for q in todo}
        for future in as_completed(futures):
            row = future.result()
            fh.write(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n")
            fh.flush()
            done.append(row)
            print(json.dumps({"qid": row["qid"], "status": row["status"], "score": row["score"],
                              "completed": len(done), "planned": len(questions)}), flush=True)
    done.sort(key=lambda r: manifest["planned_qids"].index(r["qid"]))
    summary = summarize(done, planned_n=len(questions))
    if failed_banks and variant != "stored_campaign":
        summary.update(evaluation_valid=False, writer_failed_banks=len(failed_banks))
    summary.update({"variant": variant, "core": core_name, "reader": reader_name,
                    "manifest_hash": digest(manifest), "partition": partition,
                    "evaluation_provenance": manifest["evaluation_provenance"],
                    "claim": "Measured on this exact panel only; no global optimum claim"})
    atomic_json(out / "summary.json", summary)
    return summary
