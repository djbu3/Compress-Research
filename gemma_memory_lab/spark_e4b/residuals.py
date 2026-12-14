"""Development-only empirical signed errors. Test forecasts receive just the records."""
from collections import Counter,defaultdict
from statistics import mean
from math import prod
import json
from discovery import plan as development,grounded
from localize import plan,index
from jobs import result,get
from board import identity
from execute import integer
from mechanism_score import interval
from operation_score import discrimination


def observable(group):
    return ("same day" in group[0],len([m for m in group if " depot" in m])>1,
            any("one box" in m for m in group))


def fit():
    cases,seq=development()
    identity("g","discovery")
    assert get("g/discovery.job")=={"seed":17,"inputs":[v for i,k,v in seq]}
    residual=Counter()
    hist=defaultdict(Counter)
    for (i,k,v),r in zip(seq,result("g","discovery"),strict=True):
        c=cases[i]
        if k not in c.weight:
            continue
        e=integer(r)-c.weight[k]
        residual[i]+=e
        hist[observable(index(c.messages)[k])][e]+=1
    assert len(residual)==len(cases)
    return hist,mean(int(x==0) for x in residual.values())


def predict(history,hist):
    dist=Counter({0:1.0})
    rates=[]
    for key,items in index(history).items():
        counts=hist[observable(items)]
        assert counts
        total=sum(counts.values())
        rates.append(counts[0]/total)
        nxt=Counter()
        for x,p in dist.items():
            for y,n in counts.items():
                nxt[x+y]+=p*n/total
        dist=nxt
    return prod(rates),dist[0]


def evaluate():
    hist,p0=fit()
    cases,seq=plan()
    forecasts=[predict(c.messages,hist) for c in cases]
    identity("g","localize")
    assert get("g/localize.job")=={"seed":17,"inputs":[v for i,m,k,v in seq]}
    known=defaultdict(dict)
    for (i,m,k,v),r in zip(seq,result("g","localize"),strict=True):
        if m=="full":
            known[i][k]=integer(r)
    successes=[]
    scores=defaultdict(list)
    for i,c in enumerate(cases):
        pred=known[i]
        assert set(pred)==set(c.weight)
        hit=int(None not in pred.values() and sum(pred.values())==sum(c.weight.values()))
        successes.append(hit)
        for name,p in zip(("product","convolution"),forecasts[i],strict=True):
            scores[name].append((c.block,p,hit))
    out=dict(cases=len(cases),correct=sum(successes),development_success=p0,
             pooled_brier=mean((p0-y)**2 for y in successes))
    for name,rows in scores.items():
        by=defaultdict(list)
        for b,p,y in rows:
            by[b].append((p0-y)**2-(p-y)**2)
        iv=interval([mean(v) for k,v in sorted(by.items())])
        out[name]=dict(expected_correct=sum(p for b,p,y in rows),auc=discrimination([(y,p) for b,p,y in rows]),
                 brier=mean((p-y)**2 for b,p,y in rows),improvement=iv["pp"]/100,
                 ci95=[z/100 for z in iv["ci95"]])
    return out


if __name__=="__main__":
    print(json.dumps(evaluate(),indent=2))
