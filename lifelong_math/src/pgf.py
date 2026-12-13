"""Exact finite prefix cost distributions for a fixed sufficient set."""
from common import *
def cdf(costs,base,budgets,p):
    if base>budgets[-1]:return np.zeros(len(budgets))
    if not costs:return np.asarray([int(base<=v) for v in budgets],float)
    v=np.zeros(1+min(sum(costs),budgets[-1]-base));v[0]=1.
    for c in costs:
        if c>=len(v):v*=1-p
        else:
            tmp=v[:-c]*p;v*=1-p;v[c:]+=tmp
    y=np.cumsum(v)
    return np.array([0 if k<base else y[min(k-base,len(y)-1)] for k in budgets])
def risks(order,req,blocks,prices,p=.5):
    """Blocks can cover several records, but the i.i.d. comparator is per record."""
    req=set(req);G={blocks[i] for i in req}
    r=len(req);d=len(G)
    until=max(j for j,i in enumerate(order) if i in req)
    extra=[i for i in order[:until] if i not in req]
    def compute(cost,budgets):
        base=sum(cost[i] for i in req)
        group=collections.Counter()
        for j in extra:group[blocks[j]]+=cost[j]
        forced=sum(group[k] for k in G)
        allc=list(group.values());opt=[c for k,c in group.items() if k not in G]
        I=cdf([cost[i] for i in extra],base,budgets,p)
        X=cdf(allc,base,budgets,p);J=cdf(opt,base+forced,budgets,p)
        assert (J<=X+1e-8).all()
        return base,forced,I,X,J
    k,f,ik,xk,jk=compute([1]*len(order),K);l,b,ib,xb,jb=compute(prices,B)
    I=np.r_[1.,ik,ib];X=np.r_[1.,xk,xb];J=np.r_[1.,jk,jb]
    values=dict(independent=p**r*I,shared=p**d*J,background=p**r*(X-I),survival=(p**d-p**r)*X,forced=p**d*(J-X))
    assert np.allclose(values['shared']-values['independent'],values['background']+values['survival']+values['forced'])
    return dict(r=r,d=d,need=l,forced_tokens=b,forced_k=f,last=until+1),values
def flatten(meta,values):
    return dict(**meta,**{key+'_'+cut:float(row[j]) for j,cut in enumerate(CUTS) for key,row in values.items()})
