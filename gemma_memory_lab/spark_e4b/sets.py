"""Exploratory enumerations within development histories. Never a transfer cohort."""
from collections import defaultdict
import argparse
import json
from pathlib import Path
import re
from arms import READER,records,question
from jobs import get,submit
from panels import HERE,READ,catalog,digest,assemble,timeline,advanced


def actor(q,bank):
    actors={x["metadata"]["speaker"] for x in bank if x["metadata"]["subtype"]=="turn_raw"}
    mentioned={a for a in actors if re.search(r"\b"+re.escape(a)+r"\b",q,re.I)}
    return next(iter(mentioned)) if len(mentioned)==1 else None


def candidates():
    dev=set(get(HERE/"dev_ids.json"))
    rows=[(q,f) for q,f in catalog() if q["benchmark"]=="locomo"]
    groups={q["group_id"] for q,_ in rows if digest(q["qid"]) in dev}
    bygroup=defaultdict(list)
    banks={}
    for q,path in rows:
        if q["group_id"] not in groups or digest(q["qid"]) in dev:
            continue
        text=q["question"]
        plural=re.search(r"\b(?:what|which|name|list)\b.*?\b(?!does\b|was\b|has\b|his\b|this\b)[a-z]{3,}s\b",text,re.I)
        if not (re.search(r"\bhow many\b",text,re.I) or plural):
            continue
        if path not in banks:
            banks[path]=get(path)
        who=actor(text,banks[path])
        if who:
            bygroup[q["group_id"]].append(digest(q["qid"]))
    assert len(bygroup)==5
    out=[]
    for g,ids in sorted(bygroup.items()):
        print(len(ids),"eligible")
        out.extend(sorted(ids,key=lambda h:digest("sets-v1/"+h))[:5])
    return out


def build(ids,rep):
    data=[]
    targets=[]
    raw=[]
    wide=[]
    diary=[]
    index={digest(q["qid"]):(q,f) for q,f in catalog()}
    for key in ids:
        q,f=index[key]
        bank=get(f)
        v,rank,groups=assemble(q["question"],q.get("question_date"),bank)
        who=actor(v["question"],bank)
        assert who
        positions=[i for i,x in enumerate(bank)
                   if x["metadata"].get("source_owner",x["metadata"]["speaker"])==who]
        assert positions
        raw.append([READER,records(v,"raw")+"\n\n"+question(v)])
        wide.append(advanced(v,rank,groups,bank)["wide"])
        diary.append([READ,timeline(positions,bank)+"\n\n"+question(v)])
        data.append(v)
        targets.append({k:q.get(k) for k in ("qid","group_id","benchmark","gold","rubric")})
    for f,values in [("sets",data),("sets_targets",targets)]:
        path=Path(f+".json")
        if path.exists():
            assert get(path)==values
        else:
            path.write_text(json.dumps(values,ensure_ascii=False))
    for arm,messages in [("raw",raw),("wide",wide),("diary",diary)]:
        print(arm,"maximum input characters",max(len(x[1]) for x in messages))
        submit("g",f"sets_{arm}_{rep}",messages,17+rep)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--repeat",type=int,default=0)
    args=p.parse_args()
    ids=candidates()
    target=HERE/"sets_ids.json"
    if target.exists():
        assert ids==get(target)
    else:
        target.write_text(json.dumps(ids,indent=2)+"\n")
    build(ids,args.repeat)
