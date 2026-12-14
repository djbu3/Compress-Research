"""No supplied entity list, event IDs or correct dates. Branch only on question text."""
import argparse
from collections import Counter
import json
import re
from datetime import date
from pathlib import Path
from jobs import get,result,submit
from panels import HERE,catalog,digest,assemble,advanced
from arms import question
from board import identity

DAY=re.compile(r"^how many days\b",re.I)
CURRENT=re.compile(r"\b(still|remaining|remain|now|currently|latest|current|changed|as of|yet)\b",re.I)
EVENTS="""Recover the history needed to resolve the last question. Extract each relevant action, correction, statement of current fact or plan in event order. Preserve who, which object, what changed, and event time separately from report time. Do not overwrite an unrelated object. Include any unresolved uncertainty. Use only these records. Write the history without answering the question."""
DATES="""Use the supplied records to identify the two calendar dates for the elapsed time in the last question. Resolve event dates, not the dates of their reports. If a boundary is today, now, ago or since then use the asked-on date for today. Do not calculate a difference. If two exact dates are not supported or the question is not a calendar interval, reply UNKNOWN. """
SUFFIX={"both":"Return only two dates in YYYY-MM-DD format, earlier first, separated by a comma.",
        "earlier":"Return only the earlier date in YYYY-MM-DD format.",
        "later":"Return only the later date in YYYY-MM-DD format."}


def source():
    used=set(sum([get(HERE/(k+"_ids.json")) for k in ("dev","reserved","sets","count")],[]))
    chosen=[]
    for r,f in catalog():
        if digest(r["qid"]) in used:
            continue
        q=r["question"]
        if DAY.search(q) or CURRENT.search(q):
            chosen.append((r,f))
    return chosen


def save(path,x):
    if path.exists():
        assert get(path)==x
    else:
        path.write_text(json.dumps(x,ensure_ascii=False))


def build():
    chosen=source()
    save(HERE/"ops_ids.json",[digest(r["qid"]) for r,f in chosen])
    panel=[]
    targets=[]
    prompts=[]
    for r,f in chosen:
        bank=get(f)
        view,rank,grouped=assemble(r["question"],r.get("question_date"),bank)
        method="wide" if r["benchmark"]=="locomo" else "focus"
        prompts.append(advanced(view,rank,grouped,bank)[method])
        panel.append(dict(question=view["question"],date=view["date"]))
        targets.append({k:r.get(k) for k in ("qid","group_id","benchmark","gold","rubric")})
    save(Path("ops.json"),panel)
    save(Path("ops_targets.json"),targets)
    print(Counter((r["benchmark"],"days" if DAY.search(r["question"]) else "current") for r,f in chosen))
    submit("g","ops_base",prompts)
    for k,s in SUFFIX.items():
        submit("g","ops_"+k,[[DATES+s,x[1]] for v,x in zip(panel,prompts,strict=True) if DAY.search(v["question"])])
    submit("g","ops_events",[[EVENTS,x[1]] for v,x in zip(panel,prompts,strict=True) if not DAY.search(v["question"])])


def state():
    history=iter(result("g","ops_events"))
    tasks=[]
    panel=get("ops.json")
    for v,(prompt,data) in zip(panel,get("g/ops_base.job")["inputs"],strict=True):
        if DAY.search(v["question"]):
            continue
        r=next(history)
        tasks.append([prompt,r.get("text","")+"\n\n"+question(v)])
    assert next(history,None) is None
    submit("g","ops_state",tasks)


def parse(rows):
    if any(r["status"]!="ok" for r in rows):
        return "failed",None
    val=[r["text"].strip(" .*\n") for r in rows]
    if any(s.upper()=="UNKNOWN" for s in val):
        return "unknown",None
    if len(rows)==1:
        val=[v.strip() for v in val[0].split(",")]
    if len(val)!=2 or not all(re.fullmatch(r"\d{4}-\d\d-\d\d",s) for s in val):
        return "invalid",None
    try:
        a,b=map(date.fromisoformat,val)
    except ValueError:
        return "invalid",None
    if b<a:
        return "reversed",None
    return "executed",str((b-a).days)+" days"


def predict():
    tags=["base","events","state",*SUFFIX]
    for k in tags:
        identity("g","ops_"+k)
    rows={k:iter(result("g","ops_"+k)) for k in tags}
    out={k:[] for k in ("base","joint","separate","agreement","automatic")}
    status=Counter()
    for view in get("ops.json"):
        base=next(rows["base"])
        out["base"].append(base)
        if DAY.search(view["question"]):
            mode,v=parse([next(rows["both"])])
            op,w=parse([next(rows["earlier"]),next(rows["later"])])
            status["joint/"+mode]+=1
            status["separate/"+op]+=1
            for tag,key,answer in (("joint",mode,v),("separate",op,w)):
                out[tag].append({"status":"ok","text":answer} if answer else
                             (base if key=="unknown" else {"status":"incomplete"}))
            if "failed" in (mode,op):
                z={"status":"incomplete"}
            elif v and v==w:
                status["agreement"]+=1
                z={"status":"ok","text":v}
            else:
                status["direct_fallback"]+=1
                z=base
            out["agreement"].append(z)
            out["automatic"].append(out["separate"][-1])
        else:
            e,y=next(rows["events"]),next(rows["state"])
            if e["status"]!="ok":
                y={"status":"incomplete"}
            for k in ("joint","separate","agreement"):
                out[k].append(base)
            out["automatic"].append(y)
    assert all(next(x,None) is None for x in rows.values())
    return out,status


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--state",action="store_true")
    if p.parse_args().state:
        state()
    else:
        build()
