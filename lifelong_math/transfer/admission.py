"""Retention mechanisms. No query, evidence or benchmark imports."""
import numpy as np
from collections import deque
import time
P=(.1,.25,.5,.75)
BUDGETS=(1000,1500,3000,6000)
MODES=('independent','session','pairs','shuffled')
SEEDS=tuple(range(3721,3729))

def classes(n,rng):
    order=rng.permutation(n)
    def pairs(a):
        partner=np.empty(n,dtype=int)
        partner[a[::2]]=a[::2]
        partner[a[1::2]]=a[:-1:2]
        return partner
    return {'independent':np.arange(n),'session':np.zeros(n,dtype=int),
            'pairs':pairs(np.arange(n)),'shuffled':pairs(order)}

def threshold_stream(sizes,seed,replica):
    """Fresh exogenous i.i.d. marks at arrival. One tape per simulation replicate.
    For efficient nested Monte Carlo, return each record's first admission threshold.
    A deployed sampler tosses one draw per group and immediately appends or drops.
    """
    rng=np.random.default_rng([seed,replica])
    trace={k:[] for k in MODES}
    for n in sizes:
        v=rng.random(n)
        for k,indices in classes(n,rng).items():trace[k].append(v[indices])
    return {k:(np.concatenate(v) if v else np.empty(0)) for k,v in trace.items()}

def bounded(cost,sizes,by_session,cap):
    """Strict FIFO of complete units. Skip any incoming unit too large on its own."""
    q=deque();total=0;off=0;trace=[]
    for n in sizes:
        for lo,hi in ([(off,off+n)] if by_session else ((i,i+1) for i in range(off,off+n))):
            c=sum(cost[lo:hi])
            if c>cap:continue
            while total+c>cap:
                total-=q.popleft()[-1]
            q.append((lo,hi,c));total+=c
        off+=n
        assert total<=cap
        trace.append([total,[i for a,b,_ in q for i in range(a,b)]])
    return trace or [[0,[]]]
