"""Natural reliability of prompt-only probes, with output confidence and later-stage baselines."""
import numpy as np
import json
import argparse
from jobs import get
from latent_score import LAYERS,read,ridge,geometry
from transport_score import collect,probe,evaluate,sources
from operation_score import discrimination
from readout_score import load_scores
from followup_score import comparison
import intent_score


def calibrated(fit,origin,target,score):
    # Same 80 supervised questions for all trainable prompt-state predictors.
    x=origin["state"][fit]
    y=np.array([score[i] for i in fit],dtype=float)
    table={"pooled":np.full(len(target["state"]),y.mean())}
    for key,j in [("confidence",0),("margin",1),("entropy",2)]:
        table[key]=ridge(origin["metrics"][fit,j:j+1],y,target["metrics"][:,j:j+1],True)
    table["length"]=ridge(origin["length"][fit,None],y,target["length"][:,None],True)
    table["geometry"]=ridge(geometry(x),y,geometry(target["state"]),True)
    for j,site in enumerate(LAYERS):
        table["layer"+str(site)]=ridge(x[:,j],y,target["state"][:,j])
    return table


def report(values,ts,grades,ix):
    y=np.array([int(grades[i] or 0) for i in ix])
    gids=[ts[i]["group_id"] for i in ix]
    risk={k:(z[ix]-y)**2 for k,z in values.items()}
    out=dict(n=len(ix),correct=int(y.sum()),failed=sum(grades[i] is None for i in ix))
    for key,z in values.items():
        v=z[ix]
        score=dict(auc=discrimination([(int(a),float(b)) for a,b in zip(y,v,strict=True)]),
                   brier=float(risk[key].mean()))
        for ctrl in ["pooled","confidence","margin","entropy","order","restriction","post_ce"]:
            if ctrl!=key and ctrl in risk and (ctrl=="pooled" or key in ["geometry","layer30"]):
                score["vs_"+ctrl]=sources((risk[ctrl]-risk[key]).tolist(),gids)
        out[key]=score
    return out


def past_forecasts(rows,answers,training_grades,t):
    risks=[probe(r,answers["first"][i],answers["last"][i],answers["only"][i]) for i,r in enumerate(rows)]
    table={k:np.zeros(len(rows)) for k in ("order","restriction")}
    for i,r in enumerate(rows):
        for k in table:
            train=[j for j,v in enumerate(rows) if v["split"]=="fit" and t[j]["benchmark"]==t[i]["benchmark"]
                     and (risks[j][k]>.5)==(risks[i][k]>.5)]
            table[k][i]=(1+sum(training_grades[j] for j in train))/(2+len(train))
    return table


def summary(only=False,repeat=False):
    arrays=read(("chrono",) if only else ("chrono","recall","apply"))
    rows,answers=collect()
    ts=get("transport_targets.json")
    s,_=evaluate(rows,answers,ts,False,repeat)
    _,pol,test=load_scores(rows,answers,s)
    fit=[i for i,v in enumerate(rows) if v["split"]=="fit"]
    assert len(fit)==80 and set(fit).isdisjoint(test)
    assert None not in [s["chrono"][i] for i in fit]
    tables={k:calibrated(fit,arrays["chrono"],z,s["chrono"]) for k,z in arrays.items()}
    tables["chrono"].update(past_forecasts(rows,answers,s["chrono"],ts))
    gaps=np.zeros(len(rows))
    for i in test:
        gaps[i]=pol["ce"][i][0]
    tables["chrono"]["post_ce"]=1/(1+np.exp(-gaps))
    out=dict(training_n=len(fit),majority=repeat)
    for b in ("locomo","longmemeval"):
        idx=[i for i in test if ts[i]["benchmark"]==b]
        out[b]={"chrono":report(tables["chrono"],ts,s["chrono"],idx)}
    if only:
        return out
    data,a=intent_score.collect()
    t=get("intent_targets.json")
    new,_=intent_score.evaluate(data,t,a,False,repeat)
    routes=intent_score.policies(data,a,True)
    for k in ("geometry","layer30","confidence","margin","entropy"):
        routes[k]=(tables["apply"][k]>tables["recall"][k]).astype(int).tolist()
    for k,route in routes.items():
        new[k]=[new[("recall","apply")[j]][i] for i,j in enumerate(route)]
    for b in ("locomo","longmemeval"):
        idx=[i for i,z in enumerate(t) if z["benchmark"]==b]
        for mode in ("recall","apply"):
            out[b][mode]=report(tables[mode],t,new[mode],idx)
        out[b]["selection"]={k:dict(selected_apply=sum(route[i] for i in idx),
                **{"vs_"+ctrl:comparison(t,idx,new[k],new[ctrl])
                   for ctrl in ("recall","apply","rule","ce")}) for k,route in routes.items()}
    return out


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--only",action="store_true")
    p.add_argument("--repeat",action="store_true")
    args=p.parse_args()
    print(json.dumps(summary(args.only,args.repeat),indent=2))
