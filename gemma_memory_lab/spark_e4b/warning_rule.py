"""Prospective risk flag from two independent prompts, before direct answers are inspected."""
import argparse
import json
from collections import Counter
import numpy as np
from jobs import result
from natural_counts import graded,process
from scope_score import collect_scope
from setscope_score import collect_sets


def flag(first,second):
    return bool(first is None or second is None or first!=second)


def rate(a,b):
    return a/b if b else None


def describe(rows,cluster=True):
    cells=Counter((flag(a,b),wrong) for k,a,b,wrong in rows)
    tp,fp,fn,tn=[cells[i,j] for i,j in [(1,1),(1,0),(0,1),(0,0)]]
    tpr,fpr=rate(tp,tp+fn),rate(fp,fp+tn)
    out=dict(n=len(rows),flagged=tp+fp,flagged_errors=tp,unflagged=fn+tn,unflagged_errors=fn,
             invalid_auxiliary=sum(a is None or b is None for k,a,b,y in rows),
             sensitivity=tpr,false_positive_rate=fpr,
             auc=(1+tpr-fpr)/2 if None not in (tpr,fpr) else None,
             error_gap_pp=100*(tp/(tp+fp)-fn/(fn+tn)) if (tp+fp)*(fn+tn) else None)
    if cluster and out["error_gap_pp"] is not None:
        blocks={}
        for k,a,b,y in rows:
            blocks.setdefault(k,np.zeros((2,2)))[int(flag(a,b)),int(y)]+=1
        arr=np.stack(list(blocks.values()))
        idx=np.random.default_rng(483).integers(len(arr),size=(10000,len(arr)))
        counts=arr[idx].sum(axis=1)
        counts=counts[(counts.sum(axis=2)>0).all(axis=1)]
        p=counts[:,:,1]/counts.sum(axis=2)
        out.update(blocks=len(arr),defined_bootstraps=len(p),
                   ci95_pp=np.quantile(100*(p[:,1]-p[:,0]),[.025,.975]).tolist() if len(p) else None)
    return out


def audit(rows,cluster=True):
    return dict(all=describe(rows,cluster),
                both_valid=describe([x for x in rows if None not in x[1:3]],cluster))


def natural(role):
    ts,keys,forms,scores=graded(role)
    probes=[[process(tag,r)[1].get("text") for r in result(role,"counts_"+tag)]
            for tag in ("number","list")]
    rows=[(t["benchmark"],a,b,int(scores.get(k)!=1)) for t,a,b,k in
          zip(ts,*probes,keys["original"],strict=True)]
    return {k:audit([r for r in rows if r[0]==k],False) for k in ("locomo","longmemeval")}


def artificial(role):
    out={}
    for tag,collect,base,one,two in [
            ("scope",collect_scope,"balance","subtotal","ids"),
            ("setscope",collect_sets,"state","complement","binary")]:
        data=collect(role)
        rows=[(c.block,v[one],v[two],1-s[base]) for c,v,s,_ in data]
        out[tag]=audit(rows)
        out[tag]["worker_status"]=Counter(r["status"] for r in result(role,tag))
    out["mechanism_worker_status"]=Counter(r["status"] for r in result(role,"mechanism"))
    return out


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("role",choices=["g","r"])
    p.add_argument("--natural",action="store_true")
    args=p.parse_args()
    print(json.dumps((natural if args.natural else artificial)(args.role),indent=2))
