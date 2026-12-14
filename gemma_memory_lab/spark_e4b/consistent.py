"""Blinded, shared-verdict sensitivity analysis. Never used to select methods."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
from board import identity,report
from evaluate import BINARY, decode
from jobs import get,result,sha,submit
from gemma_memory_lab.metrics import paired_comparison


def fingerprint(messages):
    if messages[0]!=BINARY:
        raise ValueError("Only the frozen binary judge prompt is supported")
    return sha(json.dumps(messages))


def coalesce(role,panel,tables,enqueue=False):
    prefix="vote_"+role+"_"+panel
    groups={k:list(get(k+".json")) for k in tables}
    tags=list(dict.fromkeys(t for g in groups.values() for t in g))
    ts=get(panel+"_targets.json")
    assert all(not x.get("rubric") for x in ts)
    unique={}
    prior=defaultdict(list)
    positions={}
    for tags_in_table in groups.values():
        report(role,panel,tags_in_table)
    for tag in tags:
        stem=role+"_"+tag
        job=get("j/"+stem+".job")
        answers=result(role,tag)
        if "_brief_" in tag or "_ground_" in tag:
            briefs=result("g",tag.replace("_brief_","_distill_").replace("_ground_","_distill_"))
            for a,b in zip(answers,briefs,strict=True):
                if b["status"]!="ok":
                    a["status"]="brief_error"
        scores=result("j",stem)
        at=[]
        for a in answers:
            i=sum(k is not None for k in at)
            if a["status"]!="ok":
                at.append(None)
                continue
            messages=job["inputs"][i]
            key=fingerprint(messages)
            assert scores[i]["input_sha"]==key
            assert unique.setdefault(key,messages)==messages
            prior[key].append(decode(scores,[i],False))
            at.append(key)
        assert sum(k is not None for k in at)==len(scores)
        positions[tag]=at
    votes=defaultdict(list)
    for trial in range(3):
        name=prefix+"_"+str(trial)
        order=sorted(unique,key=lambda k:sha(f"order-{trial}/"+k))
        prompts=[unique[k] for k in order]
        if enqueue:
            submit("j",name,prompts)
            continue
        assert get("j/"+name+".job")=={"seed":17,"inputs":prompts}
        identity("j",name)
        scored=result("j",name)
        for i,key in enumerate(order):
            votes[key].append(decode(scored,[i],False))
    if enqueue:
        return
    def decide(v):
        if len(v)!=3 or None in v:
            return None
        return int(sum(v)>=2)
    shared={k:decide(v) for k,v in votes.items()}
    info={"original_n":sum(map(len,prior.values())),"unique":len(unique),
          "duplicated":sum(len(v)>1 for v in prior.values()),
          "conflicting_original":sum(len(set(v))>1 for v in prior.values()),
          "split_vote":sum(len(set(v))>1 for v in votes.values()),
          "invalid_shared":sum(s is None for s in shared.values())}
    for name,arms in groups.items():
        table={}
        for tag in arms:
            summary={}
            for suite in ("locomo","longmemeval"):
                rows=[]
                for t,k,k0 in zip(ts,positions[tag],positions[arms[0]],strict=True):
                    if t["benchmark"]!=suite:
                        continue
                    rows.append(dict(qid=t["qid"],group_id=t["group_id"],score=shared.get(k),
                                     status="ok" if shared.get(k) is not None else "error",
                                     baseline_score=shared.get(k0),
                                     baseline_status="ok" if shared.get(k0) is not None else "error"))
                comp=paired_comparison(rows)
                r={k:comp[k] for k in ("paired_n","fixes","regressions","ci95_pp","complete")}
                r.update(n=len(rows),correct=int(sum(x["score"] or 0 for x in rows)),
                         failed=sum(x["status"]!="ok" for x in rows))
                summary[suite]=r
            table[tag]=summary
        info[name]=table
    return info


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("role",choices=["r","g"])
    p.add_argument("panel",choices=["dev","reserved"])
    p.add_argument("tables",nargs="+")
    p.add_argument("--enqueue",action="store_true")
    args=p.parse_args()
    data=coalesce(args.role,args.panel,args.tables,args.enqueue)
    if data:
        print(json.dumps(data,indent=2))
