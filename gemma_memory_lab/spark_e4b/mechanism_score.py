"""Predeclared paired estimates, with resampling at source block level."""
import argparse
from collections import Counter,defaultdict
import json
import numpy as np
from board import identity
from jobs import result,get
from mechanism import generate,number


def interval(block_effect):
    x=np.asarray(block_effect,dtype=float)
    rng=np.random.default_rng(483)
    reps=rng.choice(x,(10000,len(x)),replace=True).mean(axis=1)
    return {"n_blocks":len(x),"pp":round(x.mean()*100,3),
            "ci95":[round(z*100,3) for z in np.quantile(reps,[.025,.975])]}


def kind(c,v):
    if v is None:
        return "invalid"
    if v==c.answer(c.target):
        return "correct"
    if c.overlap!="clean" and v==c.answer(c.foil):
        return "substitution"
    if c.task=="balance":
        if c.overlap!="clean" and v==c.initial-c.target-c.foil:
            return "both"
        if v==c.initial:
            return "neither"
        if v==c.target:
            return "target_verbatim"
        if v==c.foil:
            return "foil_verbatim"
    return "other"


def collect(role):
    identity(role,"mechanism")
    cases=generate()
    assert get(f"{role}/mechanism.job")=={"seed":17,"inputs":[list(c.messages) for c in cases]}
    return [(c,number(row),row["status"]) for c,row in zip(cases,result(role,"mechanism"),strict=True)]


def summarize(rows):
    cells=defaultdict(Counter)
    sub=defaultdict(Counter)
    twins=defaultdict(dict)
    positions=defaultdict(Counter)
    correct={}
    totals=Counter()
    def key(c,task):
        return (c.block,c.overlap,c.layout,c.position,c.twin,task)
    for c,x,status in rows:
        val=kind(c,x)
        correct[key(c,c.task)]=int(val=="correct")
        cell=f"{c.task}/{c.overlap}/{c.layout}"
        for stat in (totals,cells[cell]):
            stat.update(n=1,worker_failures=int(status!="ok"))
            stat[val]+=1
        if c.overlap!="clean":
            bucket=(c.block,c.overlap,c.layout,c.position,c.task)
            twins[bucket][c.twin]=(c,x,val)
            p=positions[f"{c.task}/{c.layout}/target_{c.position+1}"]
            p.update(n=1,correct=int(val=="correct"))
            if c.overlap=="near":
                sub[f"{c.task}/{c.axis}"].update(n=1,correct=int(val=="correct"))
    byblock=defaultdict(lambda:defaultdict(list))
    tracking=defaultdict(Counter)
    for (block,overlap,layout,pos,task),pair in twins.items():
        c,x,l=pair[0]
        d,y,r=pair[1]
        assert (c.initial,c.target)==(d.initial,d.target) and c.foil!=d.foil
        v=tracking[f"{task}/{overlap}"]
        v.update(pairs=1,both_correct=int(l==r=="correct"),both_substitution=int(l==r=="substitution"),
                 both_double=int(l==r=="both"),both_invalid=int(x is None and y is None),
                 changed=int(x is not None and y is not None and x!=y))
    conditional=defaultdict(Counter)
    for c,x,status in rows:
        if c.overlap=="clean":
            continue
        hit=correct[key(c,c.task)]
        byblock[c.block][c.task,c.overlap,c.layout,c.position].append(hit)
        if c.task=="balance":
            clean=correct[c.block,"clean","alone",0,0,"balance"]
            lookup=correct[key(c,"lookup")]
            if clean and lookup:
                cell=conditional[c.overlap]
                cell.update(n=1,correct=hit)
                if not hit:
                    cell[kind(c,x)]+=1
    effects=defaultdict(list)
    for block,v in sorted(byblock.items()):
        def avg(t,o=None,l=None,p=None):
            return np.mean([x for (task,overlap,layout,pos),arr in v.items() for x in arr
                            if t==task and (o is None or o==overlap)
                            and (l is None or l==layout) and (p is None or p==pos)])
        gaps={}
        for task in ("lookup","balance"):
            gaps[task]=avg(task,"far")-avg(task,"near")
            effects[task+"_far_minus_near"].append(gaps[task])
            effects[task+"_local_minus_split"].append(avg(task,l="local")-avg(task,l="split"))
            effects[task+"_last_minus_first"].append(avg(task,p=1)-avg(task,p=0))
        effects["excess_near_penalty_on_balance"].append(gaps["balance"]-gaps["lookup"])
    return dict(total=totals,cells=cells,near_by_axis=sub,position=positions,tracking=tracking,
                balance_if_clean_and_lookup_correct=conditional,
                contrasts={k:interval(x) for k,x in effects.items()})


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("role",choices=["g","r"])
    print(json.dumps(summarize(collect(p.parse_args().role)),indent=2))
