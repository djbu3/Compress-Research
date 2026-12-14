"""Paired Brier decomposition on the same questions. No scores are used to route answers."""
import numpy as np
from transport_score import sources


def components(p,q,a,b):
    p,q,a,b=map(lambda z:np.asarray(z,dtype=float),(p,q,a,b))
    assert p.shape==q.shape==a.shape==b.shape and p.ndim==1
    mean=((p+q-a-b)/2)**2
    difference=((q-p-b+a)/2)**2
    total=((p-a)**2+(q-b)**2)/2
    np.testing.assert_allclose(total,mean+difference,atol=1e-12)
    return {"total":total,"mean":mean,"difference":difference}


def partition(t,ix,s,v,arms):
    a,b=arms
    y=[int(s[a][i] or 0) for i in ix]
    z=[int(s[b][i] or 0) for i in ix]
    groups=[t[i]["group_id"] for i in ix]
    keys=("pooled","confidence","entropy","geometry","layer30","no_records")
    risk={k:components(v[a][k][ix],v[b][k][ix],y,z) for k in keys}
    control=risk["pooled"]["difference"]
    assert np.allclose(control,(np.array(y)-z)**2/4)
    def advantage(k,ctrl):
        return {name:sources((risk[ctrl][name]-term).tolist(),groups)
                for name,term in risk[k].items()}
    out={}
    for k,r in risk.items():
        out[k]=dict(mse={name:float(term.mean()) for name,term in r.items()},
                    vs_pooled=advantage(k,"pooled"),vs_confidence=advantage(k,"confidence"),
                    within_gain=sources((control-r["difference"]).tolist(),groups))
    return out
