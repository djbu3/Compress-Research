"""Offline question-level overlap of failures. Only this report joins evidence and task labels."""
from collections import Counter,defaultdict
import json
import argparse
from pathlib import Path
from board import coverage
from panels import catalog,assemble,wi,expand_links
from jobs import get
from transport import ARMS
from transport_score import collect,evaluate
from readout_score import load_scores,choose
from intent_score import DECLINE
import intent_score


def candidates(name,data,targets,answers,repeat):
    if name=="transport":
        grades,_=evaluate(data,answers,targets,False,repeat)
        _,policy,indices=load_scores(data,answers,grades)
        return ARMS,grades,indices,{i:ARMS[choose(policy["ce"][i])] for i in indices}
    grades,_=intent_score.evaluate(data,targets,answers,False,repeat)
    policy=intent_score.policies(data,answers,True)
    keys=("recall","apply")
    return keys,grades,range(len(targets)),{i:keys[j] for i,j in enumerate(policy["ce"])}


def summary(name,data,t,answers,m,labels,repeat):
    keys,scores,ids,chosen=candidates(name,data,t,answers,repeat)
    cells=defaultdict(Counter)
    for i in ids:
        def decline(k):
            return bool(DECLINE.search(answers[k][i].get("text","")))
        vals={k:int(scores[k][i] or 0) for k in keys}
        orig=keys[0]
        b=t[i]["benchmark"]
        full=m[i]["status"]=="eligible" and m[i]["required"]==m[i]["hits"]["full"]
        possible=max(vals.values())
        rejected=decline(orig)
        first=next((k for k in keys if not decline(k)),orig)
        ce=chosen[i]
        tag=labels[t[i]["qid"]]
        sections=[b+"/all",b+("/full" if full else "/other"),b+"/type/"+tag]
        if name=="intent":
            sections.append(b+("/cue" if i%2==0 else "/control"))
        for g in sections:
            cells[g].update(n=1,marked_full=int(full),baseline=vals[orig],oracle=possible,
                all_fail=1-possible,any_ungraded=int(any(scores[k][i] is None for k in keys)),
                all_fail_full=(1-possible)*full,baseline_decline=int(rejected),
                decline_correct=vals[orig]*rejected,all_fail_decline=(1-possible)*rejected,
                recoverable=possible-vals[orig],ce=vals[ce],ce_decline=int(decline(ce)),
                ce_fix=int(vals[ce]>vals[orig]),ce_loss=int(vals[ce]<vals[orig]),
                ce_fix_after_decline=int(rejected and vals[ce]>vals[orig]),
                prefer_non_decline=vals[first],heuristic_fix=int(vals[first]>vals[orig]),
                heuristic_loss=int(vals[first]<vals[orig]))
            if name=="intent":
                cells[g].update(apply=vals["apply"],empty_apply=int(scores["empty_apply"][i] or 0),
                    empty_recall=int(scores["empty_recall"][i] or 0),apply_decline=int(decline("apply")),
                    apply_repair=int(vals["apply"]>vals["recall"]),apply_loss=int(vals["apply"]<vals["recall"]),
                    apply_repair_decline=int(rejected and vals["apply"]>vals["recall"]))
    return cells


def run(name,raw):
    data,answers=collect() if name=="transport" else intent_score.collect()
    ts=get(name+"_targets.json")
    labels={r["qid"]:str(r["question_type"]) for r,f in catalog()}
    panel=data
    if name=="intent":
        panel=[]
        entries={r["qid"]:(r,f) for r,f in catalog()}
        for t in ts:
            r,f=entries[t["qid"]]
            bank=get(f)
            q=r["question"]
            view,order,_=assemble(q,r.get("question_date"),bank)
            selected=wi.focus(view["arms"]["linked"],bank,q) if r["benchmark"]=="longmemeval" else expand_links(
                bank,expand_links(bank,order[:16]))
            panel.append({"arms":{"full":selected}})
    marks=coverage(ts,panel,raw)
    return {k:summary(name,data,ts,answers,marks,labels,v) for k,v in (("primary",False),("repeat",True))}


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("panel",choices=["transport","intent"])
    p.add_argument("raw",type=Path)
    args=p.parse_args()
    print(json.dumps(run(args.panel,args.raw),indent=2))
