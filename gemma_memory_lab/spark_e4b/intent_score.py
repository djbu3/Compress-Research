"""Natural personalization test, independent grading, and transfer of the frozen role."""
from collections import Counter
from pathlib import Path
import argparse
import re
import json
import random
from jobs import get,submit,result,sha
from panels import HERE,digest
from natural_ops import save
from intent import CUE,METHODS,SEED,forms
from board import identity
from evaluate import grade_inputs,decode,PROTOCOL
from followup_score import comparison
from readout import SYSTEM
from transport_score import sources,words


DECLINE=re.compile(r"\b(?:cannot|can't|insufficient|unable|unknown|missing|not (?:stated|given|provided|mentioned|possible|specified|enough|include|contain|state|say|indicate|clear|established)|do not (?:have|know)|no (?:record|evidence|information|mention))\b",re.I)


def collect():
    data=get("intent.json")
    index=get("intent_order.json")
    plan=[(i,k) for i in range(len(data)) for k in METHODS]
    random.Random(SEED).shuffle(plan)
    assert index==[list(x) for x in plan]
    identity("g","intent")
    p=get("g/intent.job")
    orig={i:s[1] for (i,k),s in zip(plan,p["inputs"],strict=True) if k=="recall"}
    assert p==dict(seed=17,inputs=[forms(data[i],orig[i])[k] for i,k in plan])
    answers={k:[] for k in METHODS}
    actual={tag:r for tag,r in zip(plan,result("g","intent"),strict=True)}
    for i,r in enumerate(data):
        assert bool(CUE.search(r["question"]))==(i%2==0)
        for k in METHODS:
            answers[k].append(actual[i,k])
    return data,answers


def inputs(data,answers):
    return [[SYSTEM,"Question: "+r["question"]+"\nProposed answer: "+
            (answers[k][i]["text"] if answers[k][i]["status"]=="ok" else "[missing]")]
            for i,r in enumerate(data) for k in METHODS[:2]]


def policies(data,answers,heads):
    routes={"rule":[int(bool(CUE.search(r["question"]))) for r in data],
            "short":[int(len(words(x))<len(words(y))) for y,x in zip(answers["recall"],answers["apply"],strict=True)]}
    if heads:
        q=Path("readout")
        obj=get(q/"intent.decision")
        assert obj["receipt_sha"]==sha((q/"readout_receipt.json").read_text())
        assert get(q/"readout_receipt.json")==get("readout_scores.json")["receipt"]
        assert obj["input_sha"]==sha((q/"intent.inputs").read_text())
        assert get(q/"intent.inputs")==inputs(data,answers)
        for key,s in obj["gaps"].items():
            assert len(s)==len(data)
            routes[key]=[int(b>a) for a,b in s]
    return routes


def evaluate(data,t,answers,enqueue,repeat=False):
    assert PROTOCOL=="62b4a49a26dae5ae26a4230c513b82fb7f33a1c9d07627a18a621aae008bc7de"
    assert all(not a.get("rubric") and a.get("gold") is not None for a in t)
    maps={}
    unique={}
    for k in METHODS:
        prompts,indices=grade_inputs(data,t,answers[k])
        hashes=[sha(json.dumps(p)) for p in prompts]
        maps[k]=[hashes[ix[0]] if ix else None for ix in indices]
        unique.update(zip(hashes,prompts,strict=True))
    order=sorted(unique)
    tag="intent"
    if repeat:
        tag="intent_vote"
        order=[]
        for seed in (11841,20316):
            z=sorted(unique)
            random.Random(seed).shuffle(z)
            order+=z
    requests=[unique[h] for h in order]
    if enqueue:
        submit("j",tag,requests)
        return
    identity("j",tag)
    assert get("j/"+tag+".job")==dict(seed=17,inputs=requests)
    rows=result("j",tag)
    votes={h:[] for h in unique}
    for i,h in enumerate(order):
        votes[h].append(decode(rows,[i],False))
    if repeat:
        identity("j","intent")
        initial=result("j","intent")
        assert get("j/intent.job")==dict(seed=17,inputs=[unique[h] for h in sorted(unique)])
        for i,h in enumerate(sorted(unique)):
            votes[h].append(decode(initial,[i],False))
    judged={k:next((v for v in (0,1) if a.count(v)>len(a)/2),None) for k,a in votes.items()}
    return {k:[judged.get(h) for h in v] for k,v in maps.items()},dict(unique=len(unique),
        invalid=sum(x.count(None) for x in votes.values()),split=sum(0 in x and 1 in x for x in votes.values()),
        failed=sum(x is None for x in judged.values()))


def contrast(scores,indices,ts):
    def effect(i,blank):
        return int(scores[blank+"apply"][i] or 0)-int(scores[blank+"recall"][i] or 0)
    vals=[(effect(i,"")-effect(i+1,""),effect(i,"empty_")-effect(i+1,"empty_")) for i in indices]
    groups=[ts[i]["group_id"] for i in indices]
    return {k:sources(v,groups) for k,v in {
            "cue_advantage":[a for a,b in vals],"empty_cue_advantage":[b for a,b in vals],
            "record_interaction":[a-b for a,b in vals]}.items()}


def run(args):
    data,answers=collect()
    if args.inputs:
        return save(Path("readout/intent.inputs"),inputs(data,answers))
    routes=policies(data,answers,args.heads)
    t=get("intent_targets.json")
    assert [digest(r["qid"]) for r in t]==get(HERE/"intent_ids.json")
    if args.enqueue:
        return evaluate(data,t,answers,True,args.repeat)
    scores,meta=evaluate(data,t,answers,False,args.repeat)
    for k,lst in routes.items():
        scores[k]=[scores[METHODS[choice]][i] for i,choice in enumerate(lst)]
    out=dict(grading=meta,status=Counter(x["status"] for v in answers.values() for x in v))
    for b in ("locomo","longmemeval"):
        ids=[i for i,r in enumerate(t) if r["benchmark"]==b]
        positive=ids[::2]
        assert len(positive)==40 and all(t[i]["group_id"]==t[i+1]["group_id"] for i in positive)
        items={"effects":contrast(scores,positive,t)}
        for name,idx in [("all",ids),("cue",positive),("control",ids[1::2])]:
            hit=[(int(scores["recall"][i] or 0),int(scores["apply"][i] or 0)) for i in idx]
            info=dict(mixed=sum(x!=y for x,y in hit),oracle=sum(max(x,y) for x,y in hit),
                answers={k:comparison(t,idx,v,scores["recall"]) for k,v in scores.items()},
                vs_apply={k:comparison(t,idx,v,scores["apply"]) for k,v in scores.items()},
                vs_rule={k:comparison(t,idx,v,scores["rule"]) for k,v in scores.items()},
                vs_empty={k:comparison(t,idx,scores[k],scores["empty_"+k]) for k in ("apply","recall")},
                policy_empty=comparison(t,idx,scores["empty_apply"],scores["empty_recall"]),
                decline={k:sum(bool(DECLINE.search(z[i].get("text",""))) for i in idx) for k,z in answers.items()},
                apply_selected={k:sum(v[i] for i in idx) for k,v in routes.items()})
            items[name]=info
        out[b]=items
    print(json.dumps(out,indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for flag in ["enqueue","repeat","inputs","heads"]:
        parser.add_argument("--"+flag,action="store_true")
    run(parser.parse_args())
