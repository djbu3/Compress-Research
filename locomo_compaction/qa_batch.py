"""Process one full endpoint at a time. Use one shared memory prefix across each pool of questions."""
import argparse
import json
from pathlib import Path
import time
from qa import digest, run, prompt, MAX_TOKENS


def discover(folder, split):
    cohort = json.loads(Path("split_manifest.json").read_text())[split]
    meta = {r["sample_id"]:r for r in json.loads(Path("data_manifest.json").read_text())["conversations"]}
    if folder.is_absolute() or ".." in folder.parts:
        raise ValueError("Use a project-relative folder")
    endpoints, skipped = [], []
    for conv in cohort:
        expected = [s["session"] for s in meta[conv]["sessions"]]
        for d in sorted((folder/conv).glob("*_*")):
            if not d.is_dir():
                continue
            arm,track = d.name.rsplit("_",1)
            files = sorted((p for p in d.glob("*.json") if p.stem.isdigit()), key=lambda p:int(p.stem))
            if [int(p.stem) for p in files] != expected:
                skipped.append(dict(path=str(d), found=len(files), required=len(expected), reason="incomplete chain"))
                continue
            memory = json.loads(files[-1].read_text())["memory"]
            endpoints.append(dict(conv=conv,arm=arm,track=track,memory_sha256=digest(memory),
                                  endpoint=str(files[-1]),n=meta[conv]["qa"]))
    endpoints.sort(key=lambda r:(r["conv"],r["memory_sha256"],r["arm"],r["track"]))
    return endpoints,skipped


def dry(endpoints):
    from common import count
    total_in = 0
    for row in endpoints:
        memory = json.loads(Path(row["endpoint"]).read_text())["memory"]
        questions = json.loads(Path("offline",row["conv"]+".json").read_text())
        lengths = [count(prompt(memory,q["question"])) for q in questions]
        row.update(raw_prompt_tokens=sum(lengths),longest_raw_prompt=max(lengths),
                   max_new_tokens=len(lengths)*MAX_TOKENS, context_rejections=sum(n+MAX_TOKENS>32720 for n in lengths))
        total_in += sum(lengths)
    print(json.dumps(dict(framework_tokens_excluded=True, raw_prompt_tokens=total_in,
                          max_new_tokens=MAX_TOKENS*sum(r["n"] for r in endpoints),endpoints=endpoints)),flush=True)


def batch(folder, split, workers, infer):
    t0 = time.perf_counter()
    started = time.time()
    endpoints, skipped = discover(folder,split)
    if not endpoints:
        raise RuntimeError(f"No complete {split} chains in {folder}. Skipped {skipped}")
    output = Path("qa")/folder
    output.mkdir(parents=True,exist_ok=True)
    receipts = []
    status = "incomplete"
    try:
        for item in endpoints:
            print("Endpoint",item["endpoint"],flush=True)
            receipt = run(folder,item["conv"],item["arm"],item["track"],workers,infer)
            receipts.append(receipt)
            if receipt["new_requests"] >= 10 and receipt["new_errors"] == receipt["new_requests"]:
                raise RuntimeError("All new QA attempts failed on one endpoint. Inspect its preserved JSONL.")
        status = "complete"
    finally:
        report = dict(status=status, split=split, workers=workers, started_unix=started,
                      wall_seconds=time.perf_counter()-t0, skipped=skipped, completed_chains=len(receipts),
                      planned_chains=len(endpoints), new_requests=sum(r["new_requests"] for r in receipts),
                      new_errors=sum(r["new_errors"] for r in receipts), endpoints=receipts)
        with (output/(split+"_batch.runtime.log")).open("a") as fd:
            fd.write(json.dumps(report)+"\n")
        print(json.dumps({k:v for k,v in report.items() if k!="endpoints"}),flush=True)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder",type=Path)
    parser.add_argument("--workers",type=int,default=32)
    parser.add_argument("--split",choices=("dev","eval"),required=True)
    parser.add_argument("--dry-run",action="store_true")
    args = parser.parse_args()
    if args.dry_run:
        endpoints, skipped = discover(args.folder,args.split)
        print(json.dumps(dict(skipped=skipped)),flush=True)
        dry(endpoints)
    else:
        from common import infer
        batch(args.folder,args.split,args.workers,infer)
