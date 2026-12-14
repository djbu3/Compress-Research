"""Held-out test of two context interventions, before looking at the chronological answer."""
from collections import Counter,defaultdict
from pathlib import Path
from statistics import mean
import argparse
import json
import re
import random
import numpy as np
from board import identity,coverage
from jobs import get,result,submit,sha
from evaluate import grade_inputs,decode,PROTOCOL
from panels import HERE,digest
from transport import ARMS
from followup_score import comparison
from operation_score import discrimination


def collect():
    data=get("transport.json")
    order=get("transport_indices.json")
    assert len(order)==len(data)*len(ARMS)
    assert len(set(map(tuple,order)))==len(order)
    identity("g","transport")
    raw=result("g","transport")
    inputs=get("g/transport.job")["inputs"]
    answers={k:[None]*len(data) for k in ARMS}
    for (i,k),v,p in zip(order,raw,inputs,strict=True):
        assert data[i]["question"] in p[1]
        answers[k][i]=v
    return data,answers


def words(r):
    return re.findall(r"\w+",r.get("text","").casefold()) if r["status"]=="ok" else []


def distance(x,y):
    a,b=words(x),words(y)
    if not a or not b:
        return 1.
    return 1-2*(Counter(a)&Counter(b)).total()/(len(a)+len(b))


def probe(row,first,last,only):
    # Input signature deliberately excludes chronological text and reference.
    return dict(order=distance(first,last),restriction=distance(first,only),
                sessions=int(row["sessions"]>=6),length=int(len(words(first))+len(words(last))>16))


def sources(values,groups):
    blocks=defaultdict(list)
    for g,v in zip(groups,values,strict=True):
        blocks[g].append(v)
    ans=dict(improvement=round(mean(values),6),groups=len(blocks),ci95=None)
    if len(blocks)>1:
        sizes=np.array([len(x) for x in blocks.values()])
        sums=np.array([sum(x) for x in blocks.values()])
        ids=np.random.default_rng(704).integers(0,len(blocks),size=(10000,len(blocks)))
        vals=sums[ids].sum(axis=1)/sizes[ids].sum(axis=1)
        ans["ci95"]=np.quantile(vals,[.025,.975]).round(6).tolist()
    return ans


def evaluate(data,answers,targets,enqueue,repeat=False):
    assert PROTOCOL=="62b4a49a26dae5ae26a4230c513b82fb7f33a1c9d07627a18a621aae008bc7de"
    assert [digest(t["qid"]) for t in targets]==get(HERE/"transport_ids.json")
    assert all(t["gold"] is not None and not t["rubric"] for t in targets)
    keys={}
    unique={}
    for k in ARMS:
        prompts,ix=grade_inputs(data,targets,answers[k])
        hashes=[sha(json.dumps(p)) for p in prompts]
        unique.update(zip(hashes,prompts,strict=True))
        keys[k]=[hashes[x[0]] if x else None for x in ix]
    ids=sorted(unique)
    messages=[unique[k] for k in ids]
    if enqueue and not repeat:
        return submit("j","transport",messages)
    identity("j","transport")
    assert get("j/transport.job")==dict(seed=17,inputs=messages)
    verdict=result("j","transport")
    lookup={h:decode(verdict,[i],False) for i,h in enumerate(ids)}
    summary={"unique_judgements":len(ids)}
    if repeat:
        test={h for a in keys.values() for h,x in zip(a,data,strict=True)
              if h and x["split"]=="test"}
        fit={h for a in keys.values() for h,x in zip(a,data,strict=True)
             if h and x["split"]=="fit"}
        assert test.isdisjoint(fit)
        order=[]
        for seed in (61532,185311):
            seq=sorted(test)
            random.Random(seed).shuffle(seq)
            order.extend(seq)
        inputs=[unique[h] for h in order]
        if enqueue:
            return submit("j","transport_check",inputs)
        assert identity("j","transport")==identity("j","transport_check")
        assert get("j/transport_check.job")==dict(seed=17,inputs=inputs)
        votes=result("j","transport_check")
        by={h:[lookup[h]] for h in test}
        for i,h in enumerate(order):
            by[h].append(decode(votes,[i],False))
        stats=Counter(n=len(test))
        for h,items in by.items():
            assert len(items)==3
            majority=next((v for v in (0,1) if items.count(v)>=2),None)
            stats.update(missing_votes=items.count(None),failed_majority=int(majority is None),
                contains_both=int(0 in items and 1 in items),changed=int(majority!=items[0]),
                original_invalid=int(items[0] is None))
            lookup[h]=majority
        summary["test_votes"]=stats
    return {k:[lookup.get(h) for h in lst] for k,lst in keys.items()},summary


def forecast(risks,groups,failed,train,test):
    def rate(sample):
        return (1+sum(failed[i] for i in sample))/(2+len(sample))
    pred={"pooled":[rate(train)]*len(test)}
    out={}
    for m in risks[0]:
        levels=[rate([i for i in train if (risks[i][m]>.5)==bit]) for bit in (False,True)]
        flag=[risks[i][m]>.5 for i in test]
        values=[levels[j] for j in flag]
        pred[m]=values
        out[m]=dict(rates=levels,
            auc=discrimination([(failed[i],risks[i][m]) for i in test]),
            flagged=sum(flag),errors_flagged=sum(failed[i]*f for i,f in zip(test,flag,strict=True)))
    losses={k:[(failed[i]-p)**2 for i,p in zip(test,v,strict=True)] for k,v in pred.items()}
    out["pooled"]={}
    for k,v in losses.items():
        out[k]["brier"]=round(mean(v),6)
        if k!="pooled":
            for ref in (["pooled","restriction","length","sessions"] if k=="order" else ["pooled"]):
                out[k]["vs_"+ref]=sources([a-b for a,b in zip(losses[ref],v,strict=True)],[groups[i] for i in test])
    return out


def run(raw,enqueue=False,repeat=False):
    data,answers=collect()
    n=len(data)
    risks=[probe(row,answers["first"][i],answers["last"][i],answers["only"][i]) for i,row in enumerate(data)]
    plans={"consensus":["chrono" if x["order"]>.5 else "first" for x in risks],
           "restrict":["only" if x["order"]>.5 else "chrono" for x in risks]}
    targets=get("transport_targets.json")
    if enqueue:
        return evaluate(data,answers,targets,True,repeat)
    scores,summary=evaluate(data,answers,targets,False,repeat)
    for k,route in plans.items():
        scores[k]=[scores[v][i] for i,v in enumerate(route)]
    marks=coverage(targets,data,Path(raw))
    def covered(i,k):
        a=marks[i]
        return a["status"]=="eligible" and a["hits"][k]==a["required"]
    failed=[1-int(y or 0) for y in scores["chrono"]]
    groups=[t["group_id"] for t in targets]
    out={"planned":n,**summary,"answer_status":Counter(
           r["status"] for ar in answers.values() for r in ar)}
    for b in ("locomo","longmemeval"):
        fit=[i for i,t in enumerate(targets) if t["benchmark"]==b and data[i]["split"]=="fit"]
        test=[i for i,t in enumerate(targets) if t["benchmark"]==b and data[i]["split"]=="test"]
        assert (len(fit),len(test))==(40,80)
        if b=="locomo":
            assert {groups[i] for i in fit}.isdisjoint(groups[i] for i in test)
        strata={"fit":fit,"test":test,"fully_marked":[i for i in test if covered(i,"full")],
                "only_sufficient_marks":[i for i in test if covered(i,"only")],
                "distributed_marks":[i for i in test if covered(i,"full") and not covered(i,"only")]}
        for i in test:
            strata.setdefault(data[i]["family"],[]).append(i)
        out[b]={}
        for k,ix in strata.items():
            if not ix:
                out[b][k]={"n":0}
                continue
            entry=dict(n=len(ix),errors=sum(failed[i] for i in ix),
                answers={name:comparison(targets,ix,v,scores["chrono"]) for name,v in scores.items()})
            if k!="fit":
                entry["risk"]=forecast(risks,groups,failed,fit,ix)
            out[b][k]=entry
    print(json.dumps(out,indent=2))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--raw")
    p.add_argument("--enqueue",action="store_true")
    p.add_argument("--repeat",action="store_true")
    args=p.parse_args()
    run(args.raw,args.enqueue,args.repeat)
