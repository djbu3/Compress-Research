"""Offline scoring. All prompts are replayed and verified against the frozen generator."""
from collections import Counter,defaultdict
import argparse
import json
from statistics import mean
from jobs import get,result
from board import identity
from scope_test import make,plan,inputs
from execute import execute,extract
from mechanism_score import interval,collect

ARMS=("balance","arithmetic","scope","sum","ids","binary","subtotal")


def collect_scope(role):
    identity(role,"scope")
    cases=make()
    assert get(f"{role}/scope.job")=={"inputs":inputs(cases),"seed":17}
    pairs=defaultdict(dict)
    for (i,m),row in zip(plan(cases),result(role,"scope"),strict=True):
        pairs[i][m]=row
    out=[]
    for i,c in enumerate(cases):
        source=c.prompts["balance"][1].rsplit("\n",1)[0]
        public=extract(source)
        assert public==(c.initial,dict(zip(c.ids,c.amounts,strict=True)))
        values=execute(source,pairs[i])
        total=sum(v for v,h in zip(c.amounts,c.applies,strict=True) if h)
        gold=c.initial-total
        scores={k:int(v==(total if k=="sum" else gold)) for k,v in values.items()}
        out.append((c,values,scores,sum(r["status"]!="ok" for r in pairs[i].values())))
    return out


def contrast(rows,fn):
    by=defaultdict(list)
    for c,_,scores,_ in rows:
        v=fn(c,scores)
        if v is not None:
            by[c.block].append(v)
    return interval([mean(v) for k,v in sorted(by.items())])


def summarize(rows):
    stats=defaultdict(lambda:defaultdict(Counter))
    totals=Counter()
    follow=defaultdict(dict)
    for c,values,scores,fail in rows:
        totals.update(cases=1,outputs=7,worker_failures=fail)
        for k,v in scores.items():
            for label in ("all",c.layout,c.domain,c.overlap,c.layout+"/"+c.overlap,c.domain+"/"+c.overlap,
                          c.axis+"/"+c.overlap):
                stats[label][k].update(n=1,correct=v,invalid=int(values[k] is None),
                     fixes=int(v>scores["balance"]),losses=int(v<scores["balance"]))
        if c.overlap in ("near","far"):
            follow[c.block,c.layout,c.overlap][c.twin]=(c,values,scores)
    effects={}
    for bucket in ("all","near","far","both","neither","table","dialogue","travel","volunteer"):
        for k in ARMS[1:]:
            effects[k+"-balance/"+bucket]=contrast(rows,lambda c,s:
                s[k]-s["balance"] if bucket in ("all",c.overlap,c.layout,c.domain) else None)
    effects["scope-arithmetic/near"]=contrast(rows,lambda c,s:
                s["scope"]-s["arithmetic"] if c.overlap=="near" else None)
    # One near and one far pair per layout and world. Weight blocks equally.
    for layout in ("both_layouts","table","dialogue"):
        byblock=defaultdict(list)
        for c,_,s,_ in rows:
            if c.overlap not in ("near","far") or layout not in ("both_layouts",c.layout):
                continue
            byblock[c.block].append((s["balance"]-s["sum"])*(2 if c.overlap=="far" else -2))
        effects["excess_near_penalty/"+layout]=interval([mean(x) for k,x in sorted(byblock.items())])
    track=defaultdict(Counter)
    for (block,layout,overlap),tw in follow.items():
        a,x,s=tw[0]
        b,y,t=tw[1]
        for k in ARMS:
            def double(c,val):
                return val==(sum(c.amounts) if k=="sum" else c.initial-sum(c.amounts))
            track[overlap+"/"+k].update(pairs=1,
                both_correct=s[k]*t[k],both_double=int(double(a,x[k]) and double(b,y[k])),
                changed=int(x[k]!=y[k] and None not in (x[k],y[k])))
    return dict(total=totals,groups=stats,effects=effects,twins=track)


def risk_model():
    counts=defaultdict(Counter)
    for c,x,_ in collect("g"):
        if c.task=="balance" and c.overlap=="near":
            for k in ("pooled",c.axis):
                counts[k].update(wrong=int(x!=c.answer(c.target)),n=1)
    return {k:(v["wrong"]+1)/(v["n"]+2) for k,v in counts.items()}


def forecast(samples):
    rates=risk_model()
    scores=defaultdict(list)
    groups=defaultdict(Counter)
    for block,axis,y in samples:
        p,p0=rates[axis],rates["pooled"]
        scores[block].append(((y-p0)**2,(y-p)**2))
        groups[axis].update(n=1,wrong=y)
    w=sum(x["wrong"] for x in groups.values())
    n=sum(x["n"] for x in groups.values())
    concordant=sum(c["wrong"]*(d["n"]-d["wrong"])*((rates[a]>rates[b])+.5*(rates[a]==rates[b]))
                   for a,c in groups.items() for b,d in groups.items())
    effect=interval([mean(x-y for x,y in g) for k,g in sorted(scores.items())])
    return dict(n=n,errors=w,predicted=rates,observed=groups,
                auc=concordant/(w*(n-w)) if w*(n-w)>0 else None,
                pooled_brier=mean(x for g in scores.values() for x,y in g),
                axis_brier=mean(y for g in scores.values() for x,y in g),
                brier_improvement=effect["pp"]/100,ci95=[v/100 for v in effect["ci95"]])


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("role",choices=["g","r"])
    p.add_argument("--first-test",action="store_true")
    args=p.parse_args()
    if args.first_test:
        assert args.role=="r"
        out=forecast([(c.block,c.axis,int(x!=c.answer(c.target))) for c,x,_ in collect("r")
                      if c.task=="balance" and c.overlap=="near"])
    else:
        rows=collect_scope(args.role)
        out=summarize(rows)
        out["forecast"]=forecast([(c.block,c.axis,1-s["balance"]) for c,v,s,f in rows if c.overlap=="near"])
    print(json.dumps(out,indent=2))
