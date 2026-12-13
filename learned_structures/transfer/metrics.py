"""Offline scorer. Average the two name permutations within sentence before resampling."""
from collections import defaultdict
import numpy as np

def paired_interval(delta, draws=10000, seed=871332):
    """Rows are six fixed strata of equal size, columns distinct sentence keys."""
    rng=np.random.default_rng(seed)
    n=delta.shape[1]
    vals=np.zeros(draws)
    for stratum in delta:
        vals+=stratum[rng.integers(n,size=(draws,n))].mean(axis=1)/len(delta)
    lb,ub=np.quantile(vals,[.025,.975])
    return dict(mean=float(delta.mean()),lo=float(lb),hi=float(ub))

def summary(rows,predicted,reference=None,draws=10000):
    """Fraction units. Predictions per row are (child, parent) or None. Never pass PID to a model."""
    y=lambda r,p:int(isinstance(p,(tuple,list)) and tuple(p)==(r['child'],r['parent']))
    has_ref=reference is not None
    if not has_ref:reference=[None]*len(rows)
    groups=defaultdict(dict)
    for row,a,b in zip(rows,predicted,reference,strict=True):
        k=(row['pid'],row['child_first'],row['key'])
        assert row['variant'] not in groups[k]
        groups[k][row['variant']]=(y(row,a),y(row,b))
    by=defaultdict(list)
    for (pid,d,key),dct in sorted(groups.items()):
        assert sorted(dct)==[0,1]
        by[(pid,d)].append([dct[0],dct[1]])
    strata=sorted(by)
    assert len(strata)==6 and len({len(v) for v in by.values()})==1
    outcomes=np.asarray([by[k] for k in strata],dtype=float)
    pred=outcomes[:,:,:,0]
    sent=pred.mean(axis=2)
    result=dict(n=len(groups),
                accuracy=paired_interval(sent,draws=draws),
                both=float(pred.min(axis=2).mean()),
                one_rename_only=float((pred.max(axis=2)-pred.min(axis=2)).mean()),
                by_pid={k:float(sent[[i for i,(s,d) in enumerate(strata) if s==k]].mean()) for k in sorted({s for s,d in strata})},
                by_child_first={d:float(sent[[i for i,(s,a) in enumerate(strata) if a==d]].mean()) for d in (0,1)})
    if has_ref:
        diff=sent-outcomes[:,:,:,1].mean(axis=2)
        result.update(difference=paired_interval(diff,draws=draws),
                      wins=int((diff>0).sum()),losses=int((diff<0).sum()))
    return result

def smoke():
    from fewrel import load
    rows=load(smoke=True)
    truth=[(r['child'],r['parent']) for r in rows]
    flipped=[(b,a) for a,b in truth]
    first=[(r['first'],r['second']) for r in rows]
    assert summary(rows,truth,draws=10)['both']==1.
    assert summary(rows,flipped,draws=10)['accuracy']['hi']==0.
    assert summary(rows,[None]*12,draws=10)['accuracy']['mean']==0.
    assert summary(rows,[t if r['variant']==1 else None for r,t in zip(rows,truth)],draws=10)['one_rename_only']==1.
    assert summary(rows,first,flipped,draws=10)['difference']['mean']==.5
    assert summary(rows,truth,truth,draws=10)['difference']['hi']==0.
    print('6 score controls passed')
if __name__=='__main__':smoke()
