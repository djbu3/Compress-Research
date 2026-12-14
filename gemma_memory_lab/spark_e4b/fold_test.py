"""Separate normalization from independent event decisions on fresh sources."""
from collections import Counter,defaultdict
from dataclasses import dataclass,replace
import random
import argparse
import json
from jobs import submit
from revisions import make,answer,amount_map,VALIDATION,SYSTEM
from revision_score import collect
from mechanism_score import interval
from execute import answer as clean


@dataclass(frozen=True)
class Example:
    block:int
    method:str
    prompt:list
    gold:tuple


def new(seed=VALIDATION,n=48):
    output=[]
    for c in make(seed,n):
        # Alternate which initial history to show; grouping retains all lines.
        history=("aligned","crossed")[c.block%2]
        if c.history not in (history,"shared"):
            continue
        output.append(Example(c.block,c.layout+"/"+c.task,c.prompt,c.gold))
        if c.task!="codes" or c.layout!="folded":
            continue
        sys,text=c.prompt
        lines=text.splitlines()
        criteria=lines[-1].removeprefix("Which references were ").removesuffix("?")
        assert criteria.startswith("paid bookings for ")
        for row in lines[:-1]:
            ref=row.split(" | ",1)[0]
            single=f"Does booking {ref} belong to the following set of bookings? {criteria}."
            for where,source in (("isolated",row),("full","\n".join(lines[:-1]))):
                pair=[SYSTEM+" Reply YES or NO only.",source+"\n"+single]
                output.append(Example(c.block,where+"/"+ref,pair,c.gold))
    random.Random(seed+6).shuffle(output)
    assert len(output)==n*30
    return output


def score():
    cases=new()
    rows=collect("g",cases,"fold_test")
    by=defaultdict(dict)
    for c,r in zip(cases,rows,strict=True):
        by[c.block][c.method]=c,r
    totals=defaultdict(Counter)
    effects=defaultdict(list)
    for block,items in sorted(by.items()):
        c,_=items["folded/codes"]
        fees=amount_map(c.prompt)
        assert len(fees)==12
        def amount(ids):
            return sum(fees[x] for x in ids) if ids is not None else None
        gold=amount(c.gold)
        predictions={}
        sets={}
        for rep in ("arrival","grouped","folded"):
            for task in ("sum","codes"):
                z,r=items[rep+"/"+task]
                val=answer(z.prompt,task,r)
                if task=="sum":
                    predictions[rep+"/direct"]=val
                else:
                    sets[rep+"/list"]=val
        for tag in ("isolated","full"):
            bits={k:clean(items[tag+"/"+str(k)][1]) for k in fees}
            valid=all(z in ("YES","NO") for z in bits.values())
            sets["folded/"+tag]=tuple(sorted(k for k,y in bits.items() if y=="YES")) if valid else None
        for k,v in sets.items():
            predictions[k]=amount(v)
            totals[k].update(exact_membership=int(v==c.gold))
        hits={k:int(x==gold) for k,x in predictions.items()}
        for k,value in predictions.items():
            base=hits["arrival/direct"]
            totals[k].update(n=1,correct=hits[k],invalid=int(value is None),
                fixes=int(hits[k]>base),losses=int(hits[k]<base))
            for comparator in ("arrival/direct","folded/list","folded/full"):
                effects[k+" vs "+comparator].append(hits[k]-hits[comparator])
    return dict(n=len(rows),status=Counter(r["status"] for r in rows),groups=totals,
                contrasts={k:dict(fixes=v.count(1),losses=v.count(-1),**interval(v)) for k,v in effects.items()})


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--score",action="store_true")
    if p.parse_args().score:
        print(json.dumps(score(),indent=2))
    else:
        submit("g","fold_test",[c.prompt for c in new()])
