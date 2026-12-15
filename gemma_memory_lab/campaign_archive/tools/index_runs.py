"""Lossless hashes and controlled, text-free analytical views of the private runs."""
from collections import Counter, defaultdict
import csv
import gzip
import io
import json
import os
from pathlib import Path
import sys
import re
import subprocess
from snapshot import ARCH, BASE, STUDY, LAB, digest
from jobs import get, result, sha
from board import identity, coverage, MODELS
from evaluate import grade_inputs, decode
from bundles import SYNTHETIC
from luna_score import answers
import external_score
import transport_score
import intent_score
import followup_score
import natural_counts
import review

INDEX = ARCH / "index"
EARLY = "runs/access-20261214"
TABLES = {
    "screen": ("g","dev"), "repeat_panel": ("g","dev"), "confirmation": ("g","reserved"),
    "fixed_dev": ("r","dev"), "fixed_reserved": ("r","reserved"),
    "sets_first": ("g","sets"), "sets_repeat": ("g","sets")
}
ledger = []


def save(path, header, rows):
    s = io.StringIO()
    out = csv.writer(s, lineterminator="\n")
    out.writerow(header.split())
    out.writerows(rows)
    content = s.getvalue().encode()
    if path.suffix == ".gz":
        content = gzip.compress(content, compresslevel=6, mtime=0)
    path.write_bytes(content)
    print(path.name, s.getvalue().count("\n")-1, flush=True)


def experiment(stage, name, model, kind, count, state, locator, sha256="", detail=""):
    ledger.append([stage, name, model, kind, count, state, locator, sha256, detail])


def raw_rows(snapshot):
    for origin, folder in (("precursor", snapshot/"precursor"), ("current", snapshot/"lab"/STUDY)):
        os.chdir(folder)
        for path in sorted(Path().glob("[grj]/*.job")):
            role, tag = path.parent.name, path.stem
            synthetic = tag in SYNTHETIC[role]
            record = get(path.with_suffix(".result"))
            meta = record["identity"]
            assert meta["model"] == MODELS[role]
            if origin == "current":
                identity(role, tag)
                for p in (path, path.with_suffix(".result")):
                    assert digest(p) == digest(snapshot/"spark"/p)
            assert meta["worker"] in {digest(p) for p in folder.glob("*worker.py")}
            rows = result(role, tag)
            verdict = role == "j" and not synthetic
            counts = Counter()
            for i,row in enumerate(rows):
                text = row.get("text", "")
                value = ""
                if verdict:
                    value = text.strip()
                    if value not in {"0","0.5","1","CORRECT","WRONG"}:
                        value = "INVALID"
                status = row["status"]
                assert status in {"ok","invalid_format","incomplete"}
                assert row.get("finish") in {"stop","repetition", "length", None}
                counts["invalid_verdict" if value=="INVALID" else status] += 1
                yield [origin,role,tag,i,row["input_sha"],row.get("tokens_sha",""),row.get("length"),
                       status,row.get("finish"),sha(text),value]
            where = ("lab/"+STUDY if origin=="current" else "precursor")+"/"+str(path)
            stage = "synthetic" if synthetic else ("judge" if verdict else origin)
            experiment(stage, f"{role}/{tag}", meta["model"], "job", len(rows),
                       "ungraded" if origin=="precursor" else
                       ("with_failures" if counts["ok"]!=len(rows) else "complete"),
                       where, record["job_sha"], json.dumps(dict(seed=get(path)["seed"],
                       worker=meta["worker"], result_sha256=digest(path.with_suffix(".result")), counts=counts),
                       sort_keys=True))
    for path in sorted(Path("luna_private").iterdir()):
        rows = answers(path.name)
        experiment("synthetic", "luna/"+path.name, "openai/gpt-6-luna", "API", len(rows),
                   "complete" if all(x["status"]=="ok" for x in rows) else "with_failures",
                   "lab/"+STUDY+"/"+str(path), detail="OpenAI via OpenRouter, no immutable revision")
        for i,x in enumerate(rows):
            yield ["current","luna",path.name,i,x["input_sha"],"","",x["status"],"",sha(x.get("text","")),""]


def safe_marks(row):
    d = {}
    for k in ("status","required","stored","hits","sizes"):
        if k in row:
            v = row[k]
            if k=="status":
                assert v in {"eligible","unmarked","source_gap","malformed"}
            elif isinstance(v,dict):
                assert all(re.fullmatch("[a-z_0-9]+",a) and isinstance(b,int) for a,b in v.items())
            else:
                assert isinstance(v,int) or v is None
            d[k]=v
    return json.dumps(d,sort_keys=True,separators=(",",":"))


def access(snapshot):
    for p in sorted((snapshot/"lab"/EARLY).glob("*.json")):
        d = get(p)
        if isinstance(d,dict) and "rows" in d:
            experiment("access",p.stem,"none","occurrence",len(d["rows"]),"diagnostic",
                       "lab/"+EARLY+"/"+p.name,digest(p))
            for i,r in enumerate(d["rows"]):
                yield [p.stem,i,sha(r["qid"]),sha(r["group_id"]),safe_marks(r)]


def splits(snapshot):
    for p in sorted((snapshot/"lab"/"data").glob("*/questions.json")):
        for i,t in enumerate(get(p)):
            yield ["data/"+p.parent.name,i,t["benchmark"],sha(t["qid"]),sha(t["group_id"]),"catalog"]
    for p in sorted((snapshot/"lab"/EARLY).glob("*.json")):
        d = get(p)
        if isinstance(d,dict) and isinstance(d.get("dev"),list) and "holdout" in d:
            for split in ("dev","holdout"):
                for i,q in enumerate(d[split]):
                    group = d.get("question_groups",{}).get(q)
                    yield ["access/"+p.stem,i,"",sha(q),sha(group) if group else "",split]
    for p in sorted(Path().glob("*_targets.json")):
        panel = p.name[:-13]
        data = get(panel+".json")
        for i,t in enumerate(get(p)):
            yield [panel,i,t["benchmark"],sha(t["qid"]),sha(t["group_id"]),data[i].get("split",panel)]
    for label, p in [("precursor",snapshot/"precursor/targets.json"),
                     ("provisional",Path("provisional/sets_targets.json")),
                     ("external",Path("blind/targets.json"))]:
        for i,t in enumerate(get(p)):
            yield [label,i,t.get("benchmark","beam"),sha(t["qid"]),sha(t["group_id"]),label]


def join(audit,role,panel,arm,ts,pred,key,primary,repeat=None,marks=None):
    for i,t in enumerate(ts):
        hashes = key[i]
        if isinstance(hashes,list):
            hashes = "|".join(hashes)
        status = pred[i]["status"]
        assert re.fullmatch("[a-z_]+",status)
        yield [audit,role,panel,arm,i,t.get("benchmark","beam"),sha(t["qid"]),sha(t["group_id"]),
               status,sha(pred[i].get("text","")),hashes,primary[i],repeat[i] if repeat is not None else "",
               safe_marks(marks[i]) if marks else ""]


def answer_audit(snapshot):
    evaluated = {}
    for table, (role,panel) in TABLES.items():
        ts = get(panel+"_targets.json")
        data = get(panel+".json")
        if panel not in evaluated:
            evaluated[panel] = coverage(ts,data,snapshot/"raw")
        votes = defaultdict(list)
        if panel != "sets":
            for trial in range(3):
                items = result("j",f"vote_{role}_{panel}_{trial}")
                for i,v in enumerate(items):
                    votes[v["input_sha"]].append(decode(items,[i],False))
        for tag in get(table+".json"):
            preds = result(role,tag)
            if "_brief_" in tag or "_ground_" in tag:
                briefs = result("g",tag.replace("_brief_","_distill_").replace("_ground_","_distill_"))
                for a,b in zip(preds,briefs,strict=True):
                    if b["status"]!="ok":
                        a["status"]="brief_error"
            prompts, ix = grade_inputs(data,ts,preds)
            assert prompts == get(f"j/{role}_{tag}.job")["inputs"]
            judged = result("j",role+"_"+tag)
            keys = [judged[a[0]]["input_sha"] if a else None for a in ix]
            primary = [decode(judged,a,False) for a in ix]
            shared = [int(sum(votes[k])>=2) if k and len(votes[k])==3 and None not in votes[k]
                      else None for k in keys]
            yield from join(table,role,panel,tag,ts,preds,keys,primary,shared,evaluated[panel])
    for panel,mod in (("transport",transport_score),("intent",intent_score),("external",external_score)):
        data, answers, *_ = mod.collect()
        ts = get("blind/targets.json" if panel=="external" else panel+"_targets.json")
        if panel=="external":
            m,_ = mod.grade(data,ts,answers)
            first,last = m["primary"],m["majority"]
        else:
            args = (data,ts,answers) if panel=="intent" else (data,answers,ts)
            first,last = [mod.evaluate(*args,False,repeat)[0] for repeat in (False,True)]
        for arm,preds in answers.items():
            requests,ix = grade_inputs(data,ts,preds)
            keys = [[sha(json.dumps(requests[j])) for j in ids] for ids in ix]
            yield from join(panel,"g",panel,arm,ts,preds,keys,first[arm],last[arm])
    for role in ("g","r"):
        ts,keys,_,scores = natural_counts.graded(role)
        for arm,ids in keys.items():
            preds = [natural_counts.process(arm,x)[1] for x in result(role,"counts_"+arm)]
            yield from join("counts_"+role,role,"counts",arm,ts,preds,ids,[scores.get(i) for i in ids])
    ts = get("counts_targets.json")
    grades = natural_counts.graded("g")[3]
    items = result("j","review")
    grades.update({r["input_sha"]:decode(items,[i],False) for i,r in enumerate(items)})
    for arm,preds in review.predictions()[0].items():
        prompts,ix = grade_inputs(get("counts.json"),ts,preds)
        keys = [sha(json.dumps(prompts[j[0]])) if j else None for j in ix]
        yield from join("review","g","counts",arm,ts,preds,keys,[grades.get(k) for k in keys])
    for task in "heads ops units extra witness spelled local session".split():
        panel,answers,keys,scores = followup_score.score(task,archive_rows=True)
        ts = get(panel+"_targets.json")
        for arm,preds in answers.items():
            for row in join("natural_"+task,"g",panel,arm,ts,preds,keys[arm],scores[arm]):
                if task in ("witness","spelled","local","session") and row[5]!="longmemeval":
                    continue
                yield row


def main(snapshot):
    os.umask(0o077)
    INDEX.mkdir(exist_ok=True)
    save(INDEX/"raw_rows.csv.gz","study role job row input_sha256 tokens_sha256 length status finish text_sha256 verdict",
         raw_rows(snapshot))
    os.chdir(snapshot/"lab"/STUDY)
    save(INDEX/"splits.csv","panel row benchmark qid_sha256 group_sha256 split",splits(snapshot))
    save(INDEX/"occurrence.csv.gz","experiment row qid_sha256 group_sha256 marks",access(snapshot))
    save(INDEX/"answer_audit.csv.gz","table role panel arm row benchmark qid_sha256 group_sha256 status text_sha256 judge_request_sha256 primary repeat marks",answer_audit(snapshot))
    save(INDEX/"executions.csv","stage experiment model unit n outcome locator sha256 details",ledger)


if __name__=="__main__":
    main(Path(sys.argv[1]).resolve())
