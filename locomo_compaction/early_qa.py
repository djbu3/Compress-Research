"""Secondary prefix QA. Eligibility was frozen offline without method outputs."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
import fcntl
import json
from pathlib import Path
import time

import qa
from scorer import score

ELIGIBILITY_SHA = "2a3947aa5b2d0b941a723918ef153333c70dde24d25c3428758dab731a5e96d7"
CONV = "conv-41"
ARMS = ("B1","B2","JS","C2")
TRACKS = ("B","F")


def load_panel():
    text = Path("offline/conv-41-s03-eligibility.json").read_text()
    if qa.digest(text)!=ELIGIBILITY_SHA:
        raise ValueError("Eligibility digest mismatch")
    p = json.loads(text)
    labels = Path("offline/conv-41.json").read_text()
    if qa.digest(labels)!=p["qa_sha256"]:
        raise ValueError("QA digest mismatch")
    all_questions=json.loads(labels)
    return {i:all_questions[i] for i in p["eligible_qids"]}


def plan(folder,questions):
    tasks = {}
    for track in TRACKS:
        for arm in ARMS:
            src = folder/CONV/(arm+"_"+track)/"003.json"
            state = json.loads(src.read_text())
            meta = dict(conv=CONV,arm=arm,track=track,session=3)
            if any(state[k]!=v for k,v in meta.items()):
                raise ValueError(f"Unexpected endpoint identity {src}")
            memory = state["memory"]
            if qa.digest(memory)!=state["memory_hash"]:
                raise ValueError(f"Endpoint hash mismatch {src}")
            for i,q in questions.items():
                p = qa.prompt(memory,q["question"])
                tasks[(track,arm,i)] = (p, dict(**meta,qid=i,category=q["category"],question=q["question"],
                    memory_sha256=state["memory_hash"],prompt_sha256=qa.digest(p),
                    max_tokens=qa.MAX_TOKENS,eligibility_sha256=ELIGIBILITY_SHA))
    return tasks


def run(folder,workers,infer):
    started = time.time()
    start = time.perf_counter()
    if folder.is_absolute() or ".." in folder.parts:
        raise ValueError("Use a project-relative run folder")
    questions=load_panel()
    tasks=plan(folder,questions)
    dest = Path("qa")/folder/"early_s03"
    dest.mkdir(parents=True,exist_ok=True)
    path = dest/"predictions.jsonl"
    rows = {}
    with path.open("a",buffering=1) as out:
        fcntl.flock(out,fcntl.LOCK_EX|fcntl.LOCK_NB)
        for line in path.read_text().splitlines():
            row=json.loads(line)
            k=(row["track"],row["arm"],row["qid"])
            if k in rows or any(row[name]!=value for name,value in tasks[k][1].items()):
                raise ValueError(f"Duplicate or changed record {k}")
            if row["score"]!=score(questions[k[2]],row["prediction"]):
                raise ValueError(f"Score mismatch {k}")
            rows[k]=row
        resumed=len(rows)
        with ThreadPoolExecutor(max_workers=workers) as pool:
            jobs={pool.submit(qa.request,p,infer):k for k,(p,meta) in tasks.items() if k not in rows}
            for future in as_completed(jobs):
                k=jobs[future]
                result=future.result()
                row={**result,**tasks[k][1],"score":score(questions[k[2]],result["prediction"])}
                out.write(json.dumps(row,ensure_ascii=False)+"\n")
                rows[k]=row
        assert set(rows)==set(tasks)
    summary=[]
    for track in TRACKS:
        for arm in ARMS:
            values=[rows[track,arm,i] for i in questions]
            entry=dict(track=track,arm=arm,n=len(values),qa14=sum(r["score"] for r in values)/len(values),
                       errors=sum(bool(r.get("error")) for r in values),
                       in_tokens=sum(r["in_tokens"] for r in values),out_tokens=sum(r["out_tokens"] for r in values),
                       summed_request_seconds=sum(r["seconds"] for r in values))
            for cat in range(1,5):
                s=[r["score"] for r in values if r["category"]==cat]
                entry[f"cat{cat}_n"]=len(s)
                entry[f"cat{cat}"]=sum(s)/len(s) if s else None
            summary.append(entry)
            print(json.dumps(entry))
    with (dest/"scores.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(summary[0]))
        writer.writeheader()
        writer.writerows(summary)
    receipt=dict(start_unix=started,wall_seconds=time.perf_counter()-start,workers=workers,
                 resumed=resumed,new_requests=len(jobs),new_errors=sum(bool(rows[k].get("error")) for k in jobs.values()),
                 path=str(path),questions=len(questions),categories=dict(Counter(q["category"] for q in questions.values())))
    with (dest/"runtime.log").open("a") as f:
        f.write(json.dumps(receipt)+"\n")
    print(json.dumps(receipt))
    return receipt


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("folder",type=Path)
    parser.add_argument("--workers",type=int,default=24)
    args=parser.parse_args()
    from common import infer
    run(args.folder,args.workers,infer)
