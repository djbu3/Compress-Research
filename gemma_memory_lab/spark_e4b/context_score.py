"""Falsify the question-only explanation and compare two interventions on natural prompts."""
from pathlib import Path
import json
import numpy as np
from jobs import get
from panels import HERE,catalog
from context_inputs import inputs
from contrast_risk import partition
from latent_score import read,checksum,LAYERS,ridge
from latent_natural import calibrated
from transport_score import collect,evaluate,sources
from intent_score import DECLINE
from operation_score import discrimination
from followup_score import comparison
import intent_score

PREDICTORS=("pooled","confidence","margin","entropy","geometry","layer30")


def checked():
    root=Path("context")
    m=get(root/"context.json")
    prev=get("latent/manifest.json")
    assert all(m[k]==prev[k] for k in ("tokenizer","template","seed","model","layers","binary_rows"))
    assert len(m["new_tokens"])==64
    for p in ("context_forward.py","latent_forward.py","latent_base.py","jobs.py"):
        origin=Path("latent") if p=="latent_base.py" else HERE
        assert m["files"][p]==checksum(origin/p)
    out={}
    for k,items in inputs():
        p=root/(k+".inputs")
        assert checksum(p)==m["inputs"][k] and get(p)==items
        path=root/(k+".npz")
        assert checksum(path)==m["outputs"][k]
        with np.load(path,allow_pickle=False) as z:
            out[k]={a:z[a].astype(np.float32) if z[a].dtype==np.float16 else z[a] for a in z}
        h=out[k]["state"]
        assert h.shape==(len(items),len(LAYERS),2560)
        assert np.allclose(np.linalg.norm(h,axis=2),1,atol=.001)
    return out


def rank(y,p,labels):
    pairs=[float(a>b)+.5*float(a==b) for a,t,k in zip(p,y,labels,strict=True) if t
           for b,u,h in zip(p,y,labels,strict=True) if not u and k==h]
    return dict(pairs=len(pairs),within_auc=float(np.mean(pairs)) if pairs else None)


def accuracy(ids,s,p):
    return discrimination([(int(s[i]),float(p[i])) for i in ids])


def diagnostic(t,idx,s,p,a,labels):
    if not idx:
        return dict(n=0)
    assert all(s[i] is not None for i in idx)
    y=np.array([int(s[i]) for i in idx])
    groups=[t[i]["group_id"] for i in idx]
    types=[labels[t[i]["qid"]] for i in idx]
    no=[i for i in idx if not DECLINE.search(a[i]["text"])]
    loss={k:(z[idx]-y)**2 for k,z in p.items()}
    out=dict(n=len(idx),correct=int(y.sum()),no_decline=len(no),no_decline_correct=int(sum(s[i] for i in no)))
    for k in ("pooled","confidence","entropy","geometry","no_records","layer30"):
        z=p[k]
        out[k]=dict(brier=float(loss[k].mean()),auc=accuracy(idx,s,z),
                no_decline_auc=accuracy(no,s,z),**rank(y,z[idx],types),
                layer30_advantage=sources((loss[k]-loss["layer30"]).tolist(),groups))
    return out


def select(t,ix,s,v,arms):
    a,b=arms
    y=s[a]
    w=s[b]
    assert all(y[i] is not None and w[i] is not None for i in ix)
    mixed=[i for i in ix if y[i]!=w[i]]
    out=dict(n=len(ix),mixed=len(mixed),base_only=sum(int(y[i]) for i in mixed),
        alternative_only=sum(int(w[i]) for i in mixed),policies={})
    out["partition"]=partition(t,ix,s,v,arms)
    for k in PREDICTORS:
        gap=v[b][k]-v[a][k]
        picked=[w[i] if d>0 else y[i] for i,d in enumerate(gap)]
        change=lambda u:float(np.mean(u)) if u else None
        out["policies"][k]=dict(selected_alternative=sum(int(gap[i]>0) for i in ix),
            ties=sum(int(gap[i]==0) for i in ix),
            same_question_auc=change([float(gap[i]*(w[i]-y[i])>0)+.5*float(gap[i]==0) for i in mixed]),
            distinguish_change_auc=accuracy(mixed,w,gap),
            avg_change_on_gain=change([gap[i] for i in mixed if w[i]]),
            avg_change_on_loss=change([gap[i] for i in mixed if y[i]]),
            vs_original=comparison(t,ix,picked,y),vs_alternative=comparison(t,ix,picked,w))
    return out


def score():
    z=read(("chrono","recall","apply"))
    z.update(checked())
    data,a=collect()
    new,ans=intent_score.collect()
    ts=get("transport_targets.json")
    t=get("intent_targets.json")
    fit=[i for i,r in enumerate(data) if r["split"]=="fit"]
    train,_=evaluate(data,a,ts,False)
    y=train["chrono"]
    assert len(fit)==80 and all(y[i] is not None for i in fit)
    origin=z["chrono"]
    empty=z["absent"]
    site=LAYERS.index(30)
    tables={}
    for k,b in [("chrono","absent"),("only","absent"),("recall","empty_recall"),("apply","empty_apply")]:
        tables[k]=calibrated(fit,origin,z[k],y)
        tables[k]["no_records"]=ridge(empty["state"][fit,site],np.array([y[i] for i in fit]),
                                               z[b]["state"][:,site])
    # Source labels join only after all forecasts have been frozen.
    labels={r["qid"]:str(r["question_type"]) for r,f in catalog()}
    result={}
    for name,repeat in (("primary",False),("majority",True)):
        target,_=evaluate(data,a,ts,False,repeat)
        other,_=intent_score.evaluate(new,t,ans,False,repeat)
        out={}
        for b in ("locomo","longmemeval"):
            test=[i for i,r in enumerate(data) if r["split"]=="test" and ts[i]["benchmark"]==b]
            transfer=[i for i,v in enumerate(t) if v["benchmark"]==b]
            assert len(test)==len(transfer)==80
            view={}
            for k in ("chrono","only"):
                view[k]=diagnostic(ts,test,target[k],tables[k],a[k],labels)
            for k in ("recall","apply"):
                view[k]=diagnostic(t,transfer,other[k],tables[k],ans[k],labels)
            view["restriction"]=select(ts,test,target,tables,("chrono","only"))
            view["instruction"]=select(t,transfer,other,tables,("recall","apply"))
            out[b]=view
        result[name]=out
    return result


if __name__=="__main__":
    print(json.dumps(score(),indent=2,allow_nan=False))
