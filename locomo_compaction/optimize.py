"""Sparse incidence is stored as immutable column -> row IDs in the trace."""
import time, warnings
import numpy as np
from scipy.optimize import linprog,milp,Bounds,LinearConstraint,OptimizeWarning
from common import count
warnings.filterwarnings('ignore','Unrecognized options',category=OptimizeWarning)
warnings.filterwarnings('ignore','Unrecognized options',category=RuntimeWarning)

def pack(pool,ids):
    return ''.join(pool[i]['text']+'\n' for i in ids)

def solve(rows,pool,edges,cap=None,greedy=False,prices=False):
    t=time.perf_counter()
    ids=[i for i in pool if edges.get(i)]
    costs=np.array([pool[i]['cost'] for i in ids],float)
    idx={k:i for i,k in enumerate(rows)}
    A=np.zeros((len(rows),len(ids)))
    for j,c in enumerate(ids):
        for k in edges[c]:A[idx[k],j]=1
    log=dict(edges={i:edges[i] for i in ids},attempts=[],prices=None,mode='JG' if greedy else 'MIP')
    if prices and ids:
        lp=linprog(costs,A_ub=-A,b_ub=-np.ones(len(rows)),options={'threads':1,'time_limit':10})
        log.update(lp_status=lp.message,lp_objective=lp.fun,lp_seconds=time.perf_counter()-t)
        if lp.success:
            y=-lp.ineqlin.marginals
            assert min(y)>=-1e-7 and (A.T@y<=costs+1e-7).all() and abs(y.sum()-lp.fun)<1e-6
            log['prices']=dict(zip(rows,y.tolist()))
    def select(B):
        st=time.perf_counter();m,n=A.shape
        run=dict(budget=B)
        log['attempts'].append(run)
        if not n:
            run['status']='empty_pool'
            return []
        if greedy:
            remain=set(rows); sel=[]; used=0
            while remain:
                options=[(len(remain.intersection(edges[c]))/pool[c]['cost'],-j,c) for j,c in enumerate(ids)
                         if B is None or used+pool[c]['cost']<=B]
                if not options: break
                gain,_,cid=max(options)
                if not gain:break
                remain.difference_update(edges[cid]);sel.append(cid);used+=pool[cid]['cost']
            for c in sel[::-1]:
                if set(edges[c])<=set().union(*(set(edges[j]) for j in sel if j!=c)):sel.remove(c)
            run.update(status='greedy',seconds=time.perf_counter()-st)
            return sorted(sel,key=ids.index)
        if B is None:
            obj=costs;con=LinearConstraint(A,1,np.inf)
        else:
            # integer costs, so B+1 gives lexicographic max rows then min cost
            obj=np.r_[costs,np.full(m,-B-1.)]
            con=[LinearConstraint(np.c_[A,-np.eye(m)],0,np.inf),LinearConstraint(np.r_[costs,np.zeros(m)],0,B)]
        r=milp(obj,integrality=1,bounds=Bounds(0,1),constraints=con,
               options={'threads':1,'time_limit':10,'mip_rel_gap':0})
        run.update(status=r.message,code=r.status,objective=r.fun,bound=getattr(r,'mip_dual_bound',None),
                   gap=getattr(r,'mip_gap',None),seconds=time.perf_counter()-st)
        if r.x is None:return []
        x=r.x[:n]>.5
        assert (A@x>=1).all() if B is None else costs@x<=B
        return [i for i,b in zip(ids,x) if b]
    chosen=select(None)
    def missed():return sorted(set(rows).difference(*(edges[i] for i in chosen)))
    log['full_tokens']=count(pack(pool,chosen)) if not missed() else None
    if cap is not None and (missed() or log['full_tokens']>cap):
        chosen=select(cap)
        delta=count(pack(pool,chosen))-cap
        if delta>0:chosen=select(max(0,cap-delta-1))
    if cap is not None and count(pack(pool,chosen))>cap:
        log['exact_failure']=True;chosen=[]
    log.update(selected=chosen,omitted=missed(),tokens=count(pack(pool,chosen)),seconds=time.perf_counter()-t)
    return log
