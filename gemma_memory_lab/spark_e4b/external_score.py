"""Independent transfer of two frozen natural policies. The grade path is isolated."""
import argparse
from collections import Counter
from pathlib import Path
import json
import random
import numpy as np
from board import identity
from context_score import PREDICTORS,checked
from contrast_risk import partition
from evaluate import grade_inputs,decode,PROTOCOL
from external_inputs import collect,FEATURES
from followup_score import comparison
from gemma_memory_lab.metrics import paired_comparison
from independent import ARMS,ROOT
from intent import CUE
from jobs import get,sha,submit,result
from latent_natural import calibrated
from latent_score import read,ridge,LAYERS,checksum
from operation_score import discrimination
from panels import HERE
from transport_score import sources
import transport_score

KEYS=(*PREDICTORS[1:],"no_records")
SEEDS=(49312,902644)


def transfer(payload):
    root=Path("external")
    m=get(root/"external.json")
    prev=get("latent/manifest.json")
    assert all(m[k]==prev[k] for k in ("tokenizer","template","seed","model","layers","binary_rows"))
    for p in ("external_forward.py","latent_forward.py","latent_base.py","jobs.py"):
        origin=Path("latent") if p=="latent_base.py" else HERE
        assert m["files"][p]==checksum(origin/p)
    out={}
    for k in FEATURES:
        p=root/(k+".inputs")
        assert checksum(p)==m["inputs"][k] and get(p)==payload[k]
        path=root/(k+".npz")
        assert checksum(path)==m["outputs"][k]
        with np.load(path,allow_pickle=False) as z:
            out[k]={a:z[a].astype(np.float32) if z[a].dtype==np.float16 else z[a] for a in z}
        h=out[k]["state"]
        assert h.shape==(160,len(LAYERS),2560)
        assert np.allclose(np.linalg.norm(h,axis=2),1,atol=.001)
    return out


def forecasts(payload):
    data=transfer(payload)
    rows,a=transport_score.collect()
    y=transport_score.evaluate(rows,a,get("transport_targets.json"),False)[0]["chrono"]
    fit=[i for i,r in enumerate(rows) if r["split"]=="fit"]
    assert len(fit)==80
    full=read(("chrono",))["chrono"]
    empty=checked()["absent"]
    site=LAYERS.index(30)
    out={}
    for k in ARMS:
        out[k]=calibrated(fit,full,data[k],y)
        out[k]["no_records"]=ridge(empty["state"][fit,site],np.array([y[i] for i in fit]),
                                    data["empty_"+k]["state"][:,site])
    return out


def grade(rows,t,outputs,enqueue=False):
    assert PROTOCOL=="62b4a49a26dae5ae26a4230c513b82fb7f33a1c9d07627a18a621aae008bc7de"
    assert all(r["rubric"] for r in t)
    unique={}
    mapping={}
    for k in ARMS:
        requests,index=grade_inputs(rows,t,outputs[k])
        keys=[sha(json.dumps(p)) for p in requests]
        unique.update(zip(keys,requests,strict=True))
        mapping[k]=[[keys[i] for i in idx] for idx in index]
    order=sorted(unique)
    more=[]
    for seed in SEEDS:
        copy=order.copy()
        random.Random(seed).shuffle(copy)
        more.extend(copy)
    votes={h:[] for h in order}
    for tag,ids in (("external",order),("external_vote",more)):
        prompts=[unique[h] for h in ids]
        if enqueue:
            submit("j",tag,prompts)
            continue
        assert identity("j",tag)==identity("j","intent")
        assert get("j/"+tag+".job")==dict(seed=17,inputs=prompts)
        response=result("j",tag)
        for j,h in enumerate(ids):
            votes[h].append(decode(response,[j],True))
    if enqueue:
        return
    summary=dict(unique=len(votes),invalid_primary=sum(v[0] is None for v in votes.values()),
             invalid_total=sum(v.count(None) for v in votes.values()),
             split=sum(len(set(v)-{None})>1 for v in votes.values()))
    modes={}
    for name in ("primary","majority"):
        verdict={h:(a[0] if name=="primary" else next((v for v in (0,.5,1) if a.count(v)>=2),None))
                 for h,a in votes.items()}
        summary["failed_"+name]=sum(s is None for s in verdict.values())
        def mean(ids):
            values=[verdict[h] for h in ids]
            return None if not values or None in values else sum(values)/len(values)
        modes[name]={k:[mean(ids) for ids in mapping[k]] for k in ARMS}
    return modes,summary


def rubric(t,s,base):
    a=paired_comparison([dict(qid=r["qid"],group_id=r["group_id"],score=x,baseline_score=y,
                     status="ok" if x is not None else "error",baseline_status="ok" if y is not None else "error")
                     for r,x,y in zip(t,s,base,strict=True)])
    return dict(mean=sum(x or 0 for x in s)/len(t),
          **{k:a[k] for k in ("improved","worsened","ties","paired_n","delta_pp","ci95_pp","complete")})


def summarize(t,fore,decision,graded):
    n=len(t)
    groups=[v["group_id"] for v in t]
    assert n==160 and set(Counter(groups).values())=={20}
    score=dict(graded)
    for k,r in decision.items():
        score[k]=[graded[ARMS[int(x)]][i] for i,x in enumerate(r)]
    strict={k:[None if v is None else int(v==1) for v in seq] for k,seq in score.items()}
    original,alt=[strict[k] for k in ARMS]
    ix=list(range(n))
    mixed=[i for i in ix if None not in (original[i],alt[i]) and original[i]!=alt[i]]
    out=dict(n=n,mixed=len(mixed),recall_only=sum(original[i] for i in mixed),
             apply_only=sum(alt[i] for i in mixed),answers={},forecasts={},groups=[])
    out["partition"]=partition(t,ix,strict,fore,ARMS)
    for k,z in strict.items():
        out["answers"][k]=dict(vs_recall=comparison(t,ix,z,original),vs_apply=comparison(t,ix,z,alt),
                     partial_vs_recall=rubric(t,score[k],score["recall"]),
                     partial_vs_apply=rubric(t,score[k],score["apply"]),
                     selected_apply=int(sum(decision[k])) if k in decision else int(k=="apply")*n)
    for group in dict.fromkeys(groups):
        ii=[i for i in ix if groups[i]==group]
        out["groups"].append(dict(n=len(ii),correct={k:sum(z[i] or 0 for i in ii) for k,z in strict.items()},
              failed={k:sum(z[i] is None for i in ii) for k,z in strict.items()}))
    for k in KEYS:
        gap=fore["apply"][k]-fore["recall"][k]
        out["forecasts"][k]=dict(ties=int(sum(gap==0)),within=(sum(
                int(gap[i]*(alt[i]-original[i])>0)+.5*int(gap[i]==0) for i in mixed)/len(mixed) if mixed else None))
        for v in ARMS:
            y=np.array([int(z or 0) for z in strict[v]])
            p=fore[v][k]
            loss=(p-y)**2
            def compare(ctrl):
                return sources(((fore[v][ctrl]-y)**2-loss).tolist(),groups)
            out["forecasts"][k][v]=dict(auc=discrimination(list(zip(y.tolist(),p.tolist(),strict=True))),
                brier=float(loss.mean()),vs_confidence=compare("confidence"),vs_empty=compare("no_records"),
                vs_pooled=compare("pooled"))
    return out


def main(enqueue=False):
    rows,a,payload=collect()
    receipt=get(ROOT/"sources.json")
    if not enqueue:
        forecasts_by_arm=forecasts(payload)
        decisions={k:forecasts_by_arm["apply"][k]>forecasts_by_arm["recall"][k] for k in KEYS}
        decisions["rule"]=[bool(CUE.search(r["question"])) for r in rows]
    t=get(ROOT/"targets.json")
    assert sha("".join(v["qid"] for v in t))==receipt["ordered_questions_sha"]
    trial=grade(rows,t,a,enqueue)
    if enqueue:
        return
    modes,meta=trial
    result=dict(source=receipt,criterion_count=sum(len(v["rubric"]) for v in t),judge=meta,
               readers={k:Counter(z["status"] for z in u) for k,u in a.items()})
    for k,v in modes.items():
        result[k]=summarize(t,forecasts_by_arm,decisions,v)
    print(json.dumps(result,indent=2,allow_nan=False))


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--enqueue",action="store_true")
    main(ap.parse_args().enqueue)
