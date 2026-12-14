"""Transfer a reader's calibrated table to reversed state questions without refitting."""
from collections import Counter,defaultdict
from statistics import mean
import argparse
import json
from jobs import get,result
from board import identity
from execute import answer
from operation import execute
from operation_score import collect,fit,predict,discrimination
from mechanism_score import interval
from polarity import plan


def score(role):
    cases,seq=plan()
    identity(role,"polarity")
    assert get(role+"/polarity.job")=={"seed":17,"inputs":[v for i,k,v in seq]}
    rates=fit(collect(role)[0])
    other=fit(collect("g" if role=="j" else "j")[0])
    rows=result(role,"polarity")
    grouped=defaultdict(dict)
    for (i,k,_),r in zip(seq,rows,strict=True):
        grouped[i][k]={"YES":1,"NO":0}.get(answer(r))
    bins=defaultdict(Counter)
    comparisons=defaultdict(Counter)
    forecast=defaultdict(list)
    for i,c in enumerate(cases):
        responses=grouped[i]
        f,g=responses["state+"],responses["state-"]
        truth=c.toggle^c.initial
        for typ in ("all",c.name,"changed" if c.toggle else "preserved",
                    "paired" if c.block//2%2 else "single"):
            comparisons[typ].update(n=1,both_right=int(f==truth and g==1-truth),
              both_wrong=int(f==1-truth and g==truth),both_yes=int(f==g==1),
              both_no=int(f==g==0),invalid=int(None in (f,g)))
        for sign in ("+","-"):
            bits={"initial":responses["initial"+sign],"action":responses["action"]}
            direct=responses["state"+sign]
            y=truth if sign=="+" else 1-truth
            initial=c.initial if sign=="+" else 1-c.initial
            p,route=predict(rates,bits)
            p_alt=predict(other,bits)[0]
            physical=predict(rates,dict(initial=responses["initial+"],action=bits["action"]))[0]
            x=execute(bits["initial"],bits["action"])
            choice=x if route=="program" else direct
            wrong=int(direct!=y)
            for bucket in ("all",c.name,"pattern"+str(initial)+str(c.toggle)):
                bins[sign+"/"+bucket].update(n=1,direct=int(direct==y),computed=int(x==y),
                    routed=int(choice==y),initial=int(bits["initial"]==initial),
                    action=int(bits["action"]==c.toggle),invalid=int(None in (direct,*bits.values())),
                    fixes=int(wrong and x==y),losses=int(not wrong and x!=y))
            forecast[sign].append((c.block,wrong,dict(pooled=rates["pooled"]["direct"],aligned=p,
                                                          other=p_alt,physical=physical)))
    effects={}
    for sign,obs in forecast.items():
        for method in ("aligned","physical","other"):
            estimates=[(y,v[method]) for i,y,v in obs]
            gains={}
            for control in ("pooled","physical","other"):
                if control==method:
                    continue
                by=defaultdict(list)
                for i,y,v in obs:
                    by[i].append((v[control]-y)**2-(v[method]-y)**2)
                ci=interval([mean(d) for _,d in sorted(by.items())])
                gains[control]=dict(improvement=ci["pp"]/100,ci95=[z/100 for z in ci["ci95"]])
            effects[sign+"/"+method]=dict(auc=discrimination(estimates),
                brier=mean((p-y)**2 for y,p in estimates),vs=gains)
    return dict(n=len(rows),status=Counter(z["status"] for z in rows),cells=bins,
                opposites=comparisons,forecast=effects)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("role",choices=["g","j"])
    print(json.dumps(score(p.parse_args().role),indent=2))
