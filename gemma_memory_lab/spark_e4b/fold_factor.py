"""Complete the 2 x 2 revision comparison after observing the primary result."""
import argparse
from collections import defaultdict,Counter
import json
from board import identity
from execute import answer as clean
from fold_test import new
from jobs import submit,result,get
from mechanism_score import interval
from revisions import answer,amount_map
from revision_score import collect


def raw_prompts(cases):
    logs={c.block:c.prompt[1].rsplit("\n",1)[0] for c in cases if c.method=="arrival/codes"}
    return [[c.prompt[0],logs[c.block]+"\n"+c.prompt[1].splitlines()[-1]]
            for c in cases if c.method.startswith("full/")]


def score():
    cases=new()
    first=collect("g",cases,"fold_test")
    prompts=raw_prompts(cases)
    identity("g","raw_decisions")
    assert get("g/raw_decisions.job")=={"seed":17,"inputs":prompts}
    more=result("g","raw_decisions")
    extra=iter(more)
    by=defaultdict(dict)
    for c,r in zip(cases,first,strict=True):
        d=by[c.block]
        d[c.method]=(c,r)
        if c.method.startswith("full/"):
            d[c.method.replace("full/","raw/")]=(c,next(extra))
    assert next(extra,None) is None
    counts=defaultdict(Counter)
    effects=defaultdict(list)
    for i,d in sorted(by.items()):
        c,r=d["arrival/codes"]
        fees=amount_map(c.prompt)
        total=sum(fees[k] for k in c.gold)
        scores={}
        for rep,mode in [("arrival","raw"),("folded","full")]:
            c,r=d[rep+"/codes"]
            choices=answer(c.prompt,"codes",r)
            bits={k:clean(d[mode+"/"+str(k)][1]) for k in fees}
            valid=set(bits.values())<={"YES","NO"}
            events=tuple(sorted(k for k,y in bits.items() if y=="YES")) if valid else None
            for name,v in [("list",choices),("binary",events)]:
                tag=rep+"/"+name
                right=int(v is not None and sum(fees[x] for x in v)==total)
                scores[tag]=right
                for category in ("all",("aligned","crossed")[i%2]):
                    counts[category+"/"+tag].update(n=1,correct=right,exact_set=int(v==c.gold),
                         invalid=int(v is None),symmetric_difference=len(set(v or ())^set(c.gold)))
        a=scores["folded/binary"]-scores["folded/list"]
        b=scores["arrival/binary"]-scores["arrival/list"]
        effects["interaction"].append(a-b)
        for left,right in [("arrival/binary","arrival/list"),("folded/binary","arrival/binary"),
                           ("folded/list","arrival/list"),("folded/binary","folded/list")]:
            effects[left+" vs "+right].append(scores[left]-scores[right])
    return dict(new_outputs=len(more),status=Counter(r["status"] for r in more),cells=counts,
          effects={k:interval(v) if k=="interaction" else dict(interval(v),fixes=v.count(1),losses=v.count(-1))
                   for k,v in effects.items()})


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--score",action="store_true")
    if p.parse_args().score:
        print(json.dumps(score(),indent=2))
    else:
        submit("g","raw_decisions",raw_prompts(new()))
