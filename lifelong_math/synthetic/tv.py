"""Screen 16. Robustness under unrestricted shifts of the template law."""
from pool import *
import csv

def worst(v,p,r):
    """Each row is a utility vector. Move up to r mass from its upper tail to a minimum."""
    order=np.argsort(-v,axis=1,kind='stable')
    mass=p[order]
    val=np.take_along_axis(v,order,axis=1)
    removed=np.minimum(mass,np.maximum(0,r-np.cumsum(mass,axis=1)+mass))
    return v@p-((val-val[:,[-1]])*removed).sum(axis=1)

def evaluate(seed):
    c=Config()
    w=objective_matrix(c,*schema(seed,c))
    inputs,_,_,future=demand(seed,c)
    out=[]
    for a in (c.alpha,1.,0.):
        f=a*w.hit+(1-a)*w.frac
        for key in ('history','mix'):
            p=inputs[key]
            expected=f@p
            base=exact(w,expected)
            assert np.allclose(worst(f,p,0),expected)
            assert np.allclose(worst(f,p,1),f.min(axis=1))
            for r in (.25,.1,.5):
                t0=now()
                z=worst(f,p,r)
                robust=exact(w,expected,z>=z.max()-1e-12)
                elapsed=now()-t0
                if a==1:
                    assert not w.hit.all(axis=1).any()
                    assert np.allclose(z,np.maximum(0,expected-r)) and base==robust
                assert z[robust]>=z[base]-1e-12
                out.append(dict(seed=seed,alpha=a,estimate=key,radius=r,ms=1000*elapsed,
                    changed=int(robust!=base),base_id=int(w.masks[base]),robust_id=int(w.masks[robust]),
                    base_worst=z[base],robust_worst=z[robust],worst_gain=z[robust]-z[base],
                    nominal_gain=expected[robust]-expected[base],base_future=f[base]@future,
                    robust_future=f[robust]@future,future_gain=(f[robust]-f[base])@future))
    return out

def main():
    from exact import table
    v=np.array([[1.,0.,0.],[.5,.5,.5]])
    p=np.array([.6,.2,.2])
    assert np.allclose(worst(v,p,.25),[.35,.5])
    rows=[row for seed in range(81001,81065) for row in evaluate(seed)]
    table('tv_trials',rows)
    out=[]
    for a in (.85,1.,0.):
        for est in ('history','mix'):
            for r in (.25,.1,.5):
                g=[t for t in rows if (t['alpha'],t['estimate'],t['radius'])==(a,est,r)]
                info=dict(alpha=a,estimate=est,radius=r,n=len(g),changes=sum(t['changed'] for t in g))
                for k in ('base_worst','robust_worst','worst_gain','nominal_gain','base_future','robust_future','future_gain','ms'):
                    x=np.array([t[k] for t in g])
                    info[k]=x.mean()
                    if k.endswith('gain'):
                        b=np.random.default_rng(701).choice(x,(5000,len(x))).mean(axis=1)
                        info[k+'_lo'],info[k+'_hi']=np.quantile(b,[.025,.975])
                out.append(info)
    table('tv',out)
    print(len(rows),'cases passed')
if __name__=='__main__':main()
