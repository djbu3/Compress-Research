"""Exploratory paired reliability supervision on frozen Gemma states. Never fit on BEAM."""
from pathlib import Path
import json
import numpy as np
from latent_score import LAYERS,read,normalize,checksum
from context_score import checked
from external_score import transfer,grade
from external_inputs import collect as external
from independent import ROOT,ARMS
from jobs import get
from intent_score import collect,evaluate
from followup_score import comparison
from transport_score import sources


def fit(x,y):
    x=np.asarray(x,dtype=np.float64)
    y=np.asarray(y,dtype=np.float64)
    assert len(x)==len(y) and y.ndim==1 and np.isfinite(y).all()
    mean=x.mean(0)
    z=normalize(x-mean)
    bias=y.mean()
    w=z.T@np.linalg.solve(z@z.T+np.eye(len(z)),y-bias)
    return np.r_[bias,mean,w]


def apply(params,x):
    n=x.shape[1]
    assert params.shape==(n*2+1,)
    z=normalize(np.asarray(x,dtype=np.float64)-params[1:n+1])
    return z@params[n+1:]+params[0]


def features(x):
    r,a=x["recall"],x["apply"]
    return dict(pointwise=np.concatenate((r,a)),difference=a-r,
                mean=(a+r)/2,blank_difference=x["empty_apply"]-x["empty_recall"])


def train(x,y):
    r,a=(np.array(y[k],dtype=float) for k in ARMS)
    assert set(np.unique([r,a]))<={0.,1.}
    d=a-r
    return {"constant":np.array([d.mean()]),**{k:fit(v,np.concatenate((r,a)) if k=="pointwise" else d)
            for k,v in features(x).items()}}


def infer(heads,x):
    f=features(x)
    out={"constant":np.full(len(x["apply"]),heads["constant"][0])}
    for k,v in f.items():
        values=apply(heads[k],v)
        if k=="pointwise":
            r,a=np.split(np.clip(values,0,1),2)
            out[k]=a-r
        else:
            out[k]=np.clip(values,-1,1)
    return out


def score(t,s,d):
    a,b=(s[k] for k in ARMS)
    ix=list(range(len(t)))
    groups=[v["group_id"] for v in t]
    mixed=[i for i in ix if None not in (a[i],b[i]) and a[i]!=b[i]]
    D=np.array([int(r or 0)-int(l or 0) for l,r in zip(a,b,strict=True)])
    loss={k:(v-D)**2 for k,v in d.items()}
    out=dict(n=len(ix),mixed=len(mixed),methods={})
    for k,u in d.items():
        z=[b[i] if u[i]>0 else a[i] for i in ix]
        out["methods"][k]=dict(apply_chosen=int(sum(u>0)),ties=int(sum(u==0)),
             mixed_correct=sum(int(z[i]) for i in mixed),mse=float(loss[k].mean()),
             vs_pointwise_mse=sources((loss["pointwise"]-loss[k]).tolist(),groups),
             vs_constant_mse=sources((loss["constant"]-loss[k]).tolist(),groups),
             **{"vs_"+j:comparison(t,ix,z,s[j]) for j in ARMS})
    return out


def panel(z):
    return {k:z[k]["state"][:,LAYERS.index(30)].astype(np.float64)
            for k in ("recall","apply","empty_recall","empty_apply")}


def run():
    root=Path("contrast")
    root.mkdir(exist_ok=True)
    x=panel({**read(ARMS),**checked()})
    data,ans=collect()
    t=get("intent_targets.json")
    labels={k:evaluate(data,t,ans,False,k=="majority")[0] for k in ("primary","majority")}
    out={}
    for key,origin in (("longmemeval","locomo"),("locomo","longmemeval"),("beam","both")):
        fit_ids=[i for i,v in enumerate(t) if origin in ("both",v["benchmark"])]
        train_x={k:v[fit_ids] for k,v in x.items()}
        train_y={k:[labels["primary"][k][i] for i in fit_ids] for k in ARMS}
        heads=train(train_x,train_y)
        receipt={}
        for k,h in heads.items():
            path=root/(origin+"-"+k+".npy")
            if not path.exists():
                np.save(path,h,allow_pickle=False)
            np.testing.assert_allclose(np.load(path,allow_pickle=False),h,rtol=1e-10,atol=1e-11)
            receipt[path.name]=checksum(path)
        if key=="beam":
            rows,responses,payload=external()
            pred=infer(heads,panel(transfer(payload)))
            targets=get(ROOT/"targets.json")
            scores,_=grade(rows,targets,responses)
            ys={k:{m:[None if v is None else int(v==1) for v in values[m]] for m in ARMS}
                for k,values in scores.items()}
        else:
            ix=[i for i,v in enumerate(t) if key==v["benchmark"]]
            assert set(ix).isdisjoint(fit_ids)
            pred=infer(heads,{k:v[ix] for k,v in x.items()})
            targets=[t[i] for i in ix]
            ys={k:{m:[s[m][i] for i in ix] for m in ARMS} for k,s in labels.items()}
        out[key]=dict(train_n=len(fit_ids),train_disagreements=sum(a!=b for a,b in
                      zip(train_y["recall"],train_y["apply"],strict=True)),receipt=receipt,
                      **{k:score(targets,s,pred) for k,s in ys.items()})
    return out


if __name__=="__main__":
    print(json.dumps(run(),indent=2,allow_nan=False))
