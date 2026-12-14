"""Retrospective only. Join source occurrence labels after inference."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
from board import report
from evaluate import evaluate
from jobs import get,result
from panels import catalog, assemble, advanced, expand_links,wi
from gemma_memory_lab.diagnostics import labels,measure


def row_summary():
    return dict(n=0,correct=0,failed=0,fixes=0,losses=0)


def trace(name,root,reader=False):
    targets=get(name+"_targets.json")
    panel=get(name+".json")
    if name=="dev":
        arms={"raw":"a_0","linked":"b_0","focus":"focus_0","wide":"wide_0",
              "brief":"dev_brief_linked_0","ground":"dev_ground_linked_0"}
    else:
        arms={key:f"reserved_{key}_0" for key in ("raw","linked","focus","wide")}
    role="g"
    if reader:
        role="r"
        arms={key:f"{name}_{key}_linked_0" for key in ("brief","ground")}
        arms={"raw":name+"_direct_raw_0","linked":name+"_direct_linked_0",**arms}
    report(role,name,list(arms.values()))
    scores={}
    for k,tag in arms.items():
        data=evaluate(role,tag,name,name+"_targets")
        items={key:iter(s) for key,s in data.items()}
        scores[k]=[next(items[t["benchmark"]]) for t in targets]
    prompts={k:get(f"{role}/{tag}.job")["inputs"] for k,tag in arms.items()}
    briefs=result("g",name+"_distill_linked_0") if "brief" in arms else [None]*len(panel)
    paths={"locomo":"locomo/locomo10.json","longmemeval":"longmemeval-s/longmemeval_s_cleaned.json"}
    marked={k:labels(k,get(root/v),None) for k,v in paths.items()}
    files={q["qid"]:f for q,f in catalog()}
    out={}
    for i,(t,p,b) in enumerate(zip(targets,panel,briefs,strict=True)):
        suite=t["benchmark"]
        bank=get(files[t["qid"]])
        view,order,episodes=assemble(p["question"],p["date"],bank)
        assert p["arms"]==view["arms"]
        selected={"raw":view["arms"]["raw"],"linked":view["arms"]["linked"]}
        if not reader:
            adv=advanced(view,order,episodes,bank)
            for k in ("wide","focus"):
                assert prompts[k][i]==adv[k]
            selected["wide"]=expand_links(bank,expand_links(bank,order[:16]))
            selected["focus"]=wi.focus(selected["linked"],bank,p["question"])
        if b is not None:
            lists=re.findall(r"\[([\d, ]+)\]",b["text"])
            refs={int(u) for m in lists for u in re.findall(r"\d+",m)}
            selected["brief"]=refs.intersection(selected["linked"])
            selected["ground"]=selected["linked"]
        m=measure(marked[suite][t["qid"]],suite,bank,selected)
        group=out.setdefault(suite,{})
        def state(k):
            if m["status"]!="eligible":
                return m["status"]
            if m["hits"][k]==m["required"]:
                return "full"
            return "partial" if m["hits"][k] else "none"
        for k in arms:
            before="linked" if k in {"brief","ground"} else "raw"
            key=state(before)+"_to_"+state(k)
            acc=group.setdefault(k,{}).setdefault(key,row_summary())
            val,status=scores[k][i]
            base,st=scores[before][i]
            acc["n"]+=1
            acc["correct"]+=int(val or 0)
            acc["failed"]+=int(status!="ok")
            if st==status=="ok":
                acc["fixes"]+=int(val>base)
                acc["losses"]+=int(val<base)
    return out


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("name")
    p.add_argument("root",type=Path)
    p.add_argument("--reader",action="store_true")
    args=p.parse_args()
    print(json.dumps(trace(args.name,args.root,args.reader),indent=2))
