"""End-of-chain QA only. The inference endpoint receives P6, final memory and a single question."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import fcntl
import hashlib
import json
from pathlib import Path
from string import Template
from time import perf_counter, time

P6 = """Use the supplied memory as the source of personal facts. You may use ordinary
general knowledge to reason from those facts, but do not invent missing personal
information. Preserve dates, quantities, people, uncertainty, and event status.
If required personal information is absent, answer "not mentioned". Do not browse
for external information. Give a concise answer without explaining this instruction.

MEMORY:
{selected_stored_state}

QUESTION:
{question}

Return JSON: {"answer":"..."}"""
MAX_TOKENS = 64


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def prompt(memory, question):
    return Template(P6.replace("{selected_stored_state}", "$memory").replace("{question}", "$question")).substitute(
        memory=memory, question=question)


def parse(text):
    """Accept a JSON object or fenced JSON. Never synthesize abstention on failure."""
    text = text.strip()
    if text.startswith("```") and text.endswith("```"):
        text = text[3:-3].strip().removeprefix("json").strip()
    obj = json.loads(text)
    if type(obj) is not dict or type(obj.get("answer")) not in (str,int,float):
        raise ValueError("Expected a single answer object")
    answer = str(obj["answer"]).strip()
    if not answer:
        raise ValueError("Empty answer")
    return answer


def request(p, infer):
    start = perf_counter()
    try:
        raw = infer(p, MAX_TOKENS, "qa")
    except Exception as e:
        raw = {"text":"", "in_tokens":0, "out_tokens":0, "seconds":perf_counter()-start,
               "error":"inference exception " + type(e).__name__}
    prediction = ""
    error = raw.get("error")
    if not error:
        try:
            prediction = parse(raw["text"])
        except (KeyError, TypeError, ValueError, AttributeError) as e:
            error = "invalid answer " + type(e).__name__
    return {**raw, "prediction":prediction, "error":error, "prompt_sha256":digest(p)}


def read_completed(path, memory_sha, prompts, identity):
    done = set()
    if path.exists():
        for line in path.read_text().splitlines():
            row = json.loads(line)
            i = row["qid"]
            if (i in done or not 0 <= i < len(prompts) or row["memory_sha256"] != memory_sha or
                    row["prompt_sha256"] != digest(prompts[i]) or any(row[k] != v for k,v in identity.items())):
                raise ValueError(f"Incompatible or duplicate prediction in {path}, qid {i}")
            done.add(i)
    return done


def run(folder, conv, arm, track, workers, infer):
    from scorer import score
    folder = Path(folder)
    if folder.is_absolute() or ".." in folder.parts:
        raise ValueError("Use a relative run folder inside this project")
    src = folder / conv / f"{arm}_{track}"
    meta = next(c for c in json.loads(Path("data_manifest.json").read_text())["conversations"]
                if c["sample_id"] == conv)
    expected = [s["session"] for s in meta["sessions"]]
    files = sorted((p for p in src.glob("*.json") if p.stem.isdigit()),key=lambda p:int(p.stem))
    if [int(p.stem) for p in files] != expected:
        raise RuntimeError(f"Endpoint blocked for incomplete session chain {src}")
    memory = json.loads(files[-1].read_text())["memory"]
    memory_sha = digest(memory)
    qa_bytes = Path(f"offline/{conv}.json").read_bytes()
    if hashlib.sha256(qa_bytes).hexdigest() != meta["offline_sha256"]:
        raise ValueError("QA view digest mismatch")
    qas = json.loads(qa_bytes)
    prompts = [prompt(memory, q["question"]) for q in qas]
    identity = dict(conv=conv, arm=arm, track=track, session=expected[-1], max_tokens=MAX_TOKENS)
    path = Path("qa")/folder/conv/f"{arm}_{track}.jsonl"
    path.parent.mkdir(parents=True,exist_ok=True)
    start = perf_counter()
    began = time()
    failures = 0
    with path.open("a", buffering=1) as out:
        fcntl.flock(out, fcntl.LOCK_EX | fcntl.LOCK_NB)
        done = read_completed(path, memory_sha, prompts, identity)
        with ThreadPoolExecutor(max_workers=workers) as pool:
            jobs = {pool.submit(request,p,infer):i for i,p in enumerate(prompts) if i not in done}
            for future in as_completed(jobs):
                i = jobs[future]
                q = qas[i]
                result = future.result()
                failures += int(bool(result.get("error")))
                row = {**result, **identity, "qid":i, "memory_sha256":memory_sha,
                       "question":q["question"], "category":q["category"],
                       "score":score(q,result["prediction"])}
                out.write(json.dumps(row, ensure_ascii=False)+"\n")
        if len(read_completed(path,memory_sha,prompts,identity)) != len(qas):
            raise RuntimeError(f"Incomplete QA file {path}")
        receipt = dict(**identity, workers=workers, resumed=len(done), new_requests=len(jobs), new_errors=failures,
                       wall_seconds=perf_counter()-start, start_unix=began, path=str(path))
        with path.with_suffix(".runtime.log").open("a") as log:
            log.write(json.dumps(receipt)+"\n")
    print(json.dumps(receipt),flush=True)
    return receipt


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for name in ("folder","conv","arm","track"):
        parser.add_argument(name)
    parser.add_argument("--workers", type=int,default=8)
    args = parser.parse_args()
    from common import infer
    run(**vars(args),infer=infer)
