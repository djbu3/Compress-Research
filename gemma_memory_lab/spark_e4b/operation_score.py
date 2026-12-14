"""Calibrate on lockers, then forecast composition errors on unseen lamp worlds."""
import argparse
from collections import Counter,defaultdict
from statistics import mean
import json
import numpy as np
from jobs import get,result
from board import identity
from execute import answer
from mechanism_score import interval
from operation import plan,execute


def collect(role):
    worlds,order,prompts=plan()
    if role=="luna":
        from luna_score import answers
        from luna import suite
        assert prompts==suite("operation")
        rows=answers("operation")
    else:
        identity(role,"operation")
        assert get(role+"/operation.job")=={"seed":17,"inputs":prompts}
        rows=result(role,"operation")
    grouped=defaultdict(dict)
    for (i,k),row in zip(order,rows,strict=True):
        grouped[i][k]={"YES":1,"NO":0}.get(answer(row))
    return [(w,grouped[i]) for i,w in enumerate(worlds)],Counter(r["status"] for r in rows)


def cell(answers):
    a,b=answers["initial"],answers["action"]
    return "pooled" if None in (a,b) else str(a)+str(b)


def fit(data):
    counts=defaultdict(Counter)
    for c,v in data:
        if c.split!="calibrate":
            continue
        y=c.first^c.toggle
        for key in {cell(v),"pooled"}:
            counts[key].update(n=1,direct=int(y!=v["state"]),program=int(y!=execute(v["initial"],v["action"])))
    return {k:{m:(s[m]+1)/(s["n"]+2) for m in ("direct","program")} for k,s in counts.items()}


def predict(calibration,observations):
    rates=calibration.get(cell(observations),calibration["pooled"])
    return rates["direct"],"program" if rates["program"]<rates["direct"] else "state"


def effect(rows,fn):
    groups=defaultdict(list)
    for c,s in rows:
        groups[c.block].append(fn(c,s))
    return interval([mean(x) for i,x in sorted(groups.items())])


def discrimination(forecasts):
    pos=[p for y,p in forecasts if y]
    neg=[p for y,p in forecasts if not y]
    return mean(int(x>y)+.5*int(x==y) for x in pos for y in neg) if pos and neg else None


def analyze(data):
    rates=fit(data)
    output=dict(frozen_rates=rates)
    for split in ("calibrate","test"):
        groups=defaultdict(Counter)
        rows=[]
        diagnose=Counter()
        records=[]
        for c,v in data:
            if c.split!=split:
                continue
            p,route=predict(rates,{k:v[k] for k in ("initial","action")})
            direct=v["state"]
            y=c.first^c.toggle
            values=dict(v,program=execute(v["initial"],v["action"]))
            values["route"]=values[route]
            truth=dict(initial=c.first,action=c.toggle,state=y,alternate=y,opposite=1-y,program=y,route=y)
            hit={k:int(z==truth[k]) for k,z in values.items()}
            for name in ("all",c.interference,c.style,"toggle" if c.toggle else "keep",
                         "true" if y else "false","pattern"+str(c.first)+str(c.toggle)):
                for k,h in hit.items():
                    groups[name+"/"+k].update(n=1,correct=h,invalid=int(values[k] is None),
                        fixes=int(h>hit["state"]),losses=int(h<hit["state"]),yes=int(values[k]==1))
            primitives=hit["initial"]*hit["action"]
            valid=None not in (v["initial"],v["action"])
            diagnose.update(n=1,both_probes_right=primitives,wrong_despite_both=primitives*(1-hit["state"]),
                both_wrong_valid=int(valid and not hit["initial"] and not hit["action"]),
                invalid_probes=int(not valid),route_program=int(route=="program"),
                wording_flip=int(None not in (direct,v["alternate"]) and direct!=v["alternate"]),
                same_on_opposites=int(None not in (direct,v["opposite"]) and direct==v["opposite"]),
                invalid_direct_or_alternate=int(None in (direct,v["alternate"])),
                invalid_direct_or_opposite=int(None in (direct,v["opposite"])))
            loss=1-hit["state"]
            hit["brier_delta"]=(rates["pooled"]["direct"]-loss)**2-(p-loss)**2
            records.append((loss,p))
            rows.append((c,hit))
        errors=[1-groups["all/"+k]["correct"]/len(rows) for k in ("initial","action","state","program")]
        a,b,d,t=errors
        # Valid XOR is wrong for exactly one wrong primitive. Missing operands always fail.
        effects={}
        for k in ("program","route","alternate","opposite"):
            effects[k+"-direct"]=effect(rows,lambda c,s:s[k]-s["state"])
        effects["route-program"]=effect(rows,lambda c,s:s["route"]-s["program"])
        effects["direct_error_minus_primitive_error_sum"]=effect(rows,lambda c,s:s["initial"]+s["action"]-s["state"]-1)
        effects["toggle_minus_keep_error"]=effect(rows,lambda c,s:(1-s["state"])*(2 if c.toggle else -2))
        blocks=defaultdict(list)
        for c,s in rows:
            blocks[c.interference,c.block].append(1-s["state"])
        # Paired and single are different blocks. Resample each group separately.
        arms=[[mean(v) for (key,i),v in blocks.items() if key==axis] for axis in ("paired","single")]
        rng=np.random.default_rng(483)
        x,z=[rng.choice(v,(10000,len(v))).mean(axis=1) for v in arms]
        effects["paired_minus_single_error"]=dict(pp=100*(mean(arms[0])-mean(arms[1])),
            ci95=np.quantile(100*(x-z),[.025,.975]).tolist())
        brier=effect(rows,lambda c,s:s["brier_delta"])
        output[split]=dict(groups=groups,diagnostics=diagnose,effects=effects,
            independence=dict(defined=not diagnose["invalid_probes"],
                predicted_xor_error=a+b-2*a*b,observed=t,residual=t-(a+b-2*a*b)),
            forecast=dict(auc=discrimination(records),brier_gain=brier["pp"]/100,
                          ci95=[x/100 for x in brier["ci95"]]))
    return output


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("role",choices=["g","j","luna"])
    data,status=collect(parser.parse_args().role)
    print(json.dumps(dict(worker=status,**analyze(data)),indent=2))
