"""Post-test measurement only. Separate global rate bias from variation among questions."""
import json
import numpy as np
from jobs import get
from latent_score import read
from latent_natural import calibrated
from external_score import forecasts,grade
from external_inputs import collect as external
from independent import ROOT,ARMS
import intent_score
import transport_score


def audit(s,p,keys,ix):
    a,b=keys
    n=len(ix)
    y=np.array([[int(s[k][i] or 0) for k in keys] for i in ix],dtype=float)
    out=dict(n=n,rate=float(y.mean()),oracle_test_rate_brier=float(y.var()),parts={})
    for method in ("pooled","confidence","entropy","geometry","layer30"):
        f=np.stack([p[k][method][ix] for k in keys],axis=1)
        e=f-y
        bias=float(e.mean()**2)
        centered=float(e.mean(1).var())
        within=float(((e[:,1]-e[:,0])**2).mean()/4)
        total=float(np.mean(e**2))
        assert abs(bias+centered+within-total)<1e-10
        out["parts"][method]=dict(predicted_rate=float(f.mean()),bias_sq=bias,
                                     centered_mean=centered,difference=within,total=total)
    x,z=[out["parts"][k] for k in ("confidence","layer30")]
    out["gain"]={k:x[k]-z[k] for k in ("bias_sq","centered_mean","difference","total")}
    return out


def run():
    data=read(("chrono","recall","apply"))
    fit,ans=transport_score.collect()
    ids=[i for i,v in enumerate(fit) if v["split"]=="fit"]
    y=transport_score.evaluate(fit,ans,get("transport_targets.json"),False)[0]["chrono"]
    v={k:calibrated(ids,data["chrono"],data[k],y) for k in ARMS}
    rows,answers=intent_score.collect()
    t=get("intent_targets.json")
    new,res,payload=external()
    p=forecasts(payload)
    labels,_=grade(new,get(ROOT/"targets.json"),res)
    reports={}
    for name in ("primary","majority"):
        s,_=intent_score.evaluate(rows,t,answers,False,name=="majority")
        out={}
        for k in ("locomo","longmemeval"):
            out[k]=audit(s,v,ARMS,[i for i,r in enumerate(t) if r["benchmark"]==k])
        binary={k:[None if z is None else int(z==1) for z in labels[name][k]] for k in ARMS}
        out["beam"]=audit(binary,p,ARMS,list(range(len(new))))
        out["beam_complete_pairs"]=audit(binary,p,ARMS,[i for i in range(len(new))
                                    if all(binary[k][i] is not None for k in ARMS)])
        for k in ("locomo","longmemeval","beam"):
            other=(get("external_scores.json")[name] if k=="beam" else
                   get("context_scores.json")[name][k]["instruction"])
            assert abs(other["partition"]["layer30"]["mse"]["total"]-out[k]["parts"]["layer30"]["total"])<1e-10
        reports[name]=out
    return reports


if __name__=="__main__":
    print(json.dumps(run(),indent=2,allow_nan=False))
