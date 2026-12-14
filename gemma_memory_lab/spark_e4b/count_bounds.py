"""Retrospective upper bound for a verifier that can only delete candidate lines."""
from collections import Counter,defaultdict
import json
import re
from review import generate
from jobs import get
from natural_counts import graded
from gemma_memory_lab.diagnostics import labels,measure
from panels import catalog,assemble,expand_links,wi
from pathlib import Path
import argparse


def bounds(raw):
    groups,_=generate()
    ts,keys,_,scores=graded("g")
    sources={r["qid"]:f for r,f in catalog()}
    src={"locomo":raw/"locomo/locomo10.json",
         "longmemeval":raw/"longmemeval-s/longmemeval_s_cleaned.json"}
    marks={k:labels(k,get(v),None) for k,v in src.items()}
    stats=defaultdict(Counter)
    for t,p,x in zip(ts,get("counts.json"),groups,strict=True):
        k=t["benchmark"]
        qid=t["qid"]
        stats[k].update(n=1)
        goal=str(t["gold"]).strip()
        if not re.fullmatch(r"\d+",goal):
            continue
        stats[k].update(integer_reference=1)
        if not x:
            stats[k].update(no_list=1)
            continue
        bank=get(sources[qid])
        view,order,_=assemble(p["question"],None,bank)
        chosen=(expand_links(bank,expand_links(bank,order[:16])) if k=="locomo" else
                wi.focus(view["arms"]["linked"],bank,p["question"]))
        m=measure(marks[k][qid],k,bank,{"chosen":chosen})
        full=m["status"]=="eligible" and m["hits"]["chosen"]==m["required"]
        gap=max(int(goal)-len(x),0)
        stats[k].update(positive_inventory=1,too_few=int(gap>0),marked_full=int(full),
                        marked_full_too_few=int(full and gap>0),equal_size=int(len(x)==int(goal)))
    return stats


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("raw",type=Path)
    print(json.dumps(bounds(p.parse_args().raw),indent=2))
