"""Integrate complete prefix retrieval over admission coins. Evaluation only."""
from analytic import *
from rank import K,B
CUTS=['full']+['k'+str(k) for k in K]+['t'+str(b) for b in B]
def cdf(costs,base,budgets,p):
    if base>max(budgets):return np.zeros(len(budgets))
    n=min(sum(costs),max(budgets)-base)+1
    poly=np.zeros(n,dtype='f8');poly[0]=1
    for c in costs:
        assert c>0
        if c<n:
            cp=poly[:-c]*p
            poly*=1-p
            poly[c:]+=cp
        else: poly*=1-p
    cp=np.cumsum(poly)
    return np.asarray([cp[min(n-1,b-base)] if b>=base else 0 for b in budgets])
def solve(order,req,sessions,costs,p=.5):
    """J forces companions and shares background. Y forces companions alone.
    X shares distractors but the marks have separate coins.
    """
    witness=set(req);W={sessions[i] for i in witness}
    r,d=len(witness),len(W)
    assert r==len(req) and d>0
    last=max(j for j,i in enumerate(order) if i in witness)
    extra=[i for i in order[:last] if i not in witness]
    def split(cost,budgets):
        base=sum(cost[i] for i in req)
        grouped=Counter()
        for i in extra:grouped[sessions[i]]+=cost[i]
        ff=sum(grouped[k] for k in W)
        I=cdf([cost[i] for i in extra],base,budgets,p)
        X=cdf(list(grouped.values()),base,budgets,p)
        Y=cdf([cost[i] for i in extra if sessions[i] not in W],base+ff,budgets,p)
        J=cdf([v for k,v in grouped.items() if k not in W],base+ff,budgets,p)
        assert (Y<=I+1e-12).all() and (J<=X+1e-12).all()
        return ff,np.array([I,X,Y,J])
    fk,vk=split([1]*len(order),K);ft,vt=split(costs,B)
    I,X,Y,J=np.column_stack((np.ones(4),vk,vt))
    metrics=dict(independent=p**r*I,shared=p**d*J,
                 survival0=(p**d-p**r)*I,forced0=p**d*(Y-I),background0=p**d*(J-Y),
                 background=p**r*(X-I),survival=(p**d-p**r)*X,forced=p**d*(J-X),
                 cond_i=I,cond_force=Y,cond_s=J)
    for suffix in ['','0']:
        assert np.allclose(metrics['shared']-metrics['independent'],
                    sum(metrics[k+suffix] for k in ('survival','forced','background')),atol=1e-10)
    return dict(r=r,d=d,last=last+1,forced_k=fk,forced_tokens=ft),metrics
def exhaustive():
    def brute(order,req,sessions,cost,p,policy):
        members={sessions[i] for i in req}
        groups=[]
        for i,s in enumerate(sessions):
            share=(policy=='all' or (policy=='extras' and i not in req)
                     or (policy=='required' and s in members))
            groups.append(('session',s) if share else ('item',i))
        units=list(dict.fromkeys(groups))
        ans=np.zeros(len(CUTS))
        for status in itertools.product([False,True],repeat=len(units)):
            kept=[i for i in order if status[units.index(groups[i])]]
            if not set(req)<=set(kept):continue
            k=max(kept.index(i) for i in req)+1;t=sum(cost[i] for i in kept[:k])
            prob=p**sum(status)*(1-p)**(len(units)-sum(status))
            ans+=prob*np.asarray([True]+[k<=b for b in K]+[t<=b for b in B])
        return ans
    rng=np.random.default_rng(471)
    for _ in range(40):
        n=int(rng.integers(3,10));order=rng.permutation(n).tolist()
        req=rng.choice(n,size=rng.integers(1,n+1),replace=False).tolist()
        sessions=rng.integers(0,4,size=n).tolist()
        cost=rng.integers(1,600,size=n).tolist();p=float(rng.random())
        meta,v=solve(order,req,sessions,cost,p)
        for policy,pred in [('indep',v['independent']),('all',v['shared']),
            ('required',v['cond_force']*p**meta['d']),('extras',v['independent']+v['background'])]:
            obs=brute(order,req,sessions,cost,p,policy)
            assert np.allclose(pred,obs,atol=1e-10),(obs,pred)
    print('Exhaustive tests passed on 40 instances and four partitions per instance')
def run():
    summary=[];by_case=[]
    for scorer in ['pointwise','fixed']:
        data=[]
        for j,lab,x,status in classified('test'):
            if status!='eligible':continue
            sh=load(f'runs/shape/{j}.json');order=load(f'runs/{scorer}/{j}.json')
            assert sorted(order)==list(range(sum(sh['blocks'])))
            ofs=np.cumsum([0]+sh['blocks']);req=[int(ofs[s]+t) for s,t in marks(lab,x['order'])[0]]
            sessions=np.repeat(np.arange(len(sh['blocks'])),sh['blocks']).tolist()
            meta,risks=solve(order,req,sessions,sh['length'])
            assert risks['independent'][0]==.5**meta['r']
            for col,key in enumerate(CUTS):
                row=dict(scorer=scorer,case=j,cut=key,**meta,**{k:float(a[col]) for k,a in risks.items()})
                data.append(row);by_case.append(row)
        for (key,),rows in group(data,'cut'):
            for tag,cases in [('all',rows),('single',[r for r in rows if r['r']==1]),
                ('r=d',[r for r in rows if r['r']==r['d']]),('r>d',[r for r in rows if r['r']>r['d']])]:
                deltas=np.array([r['shared']-r['independent'] for r in cases])
                n=len(cases);rng=np.random.default_rng(3721)
                lo,hi=np.quantile(deltas[rng.integers(0,n,(4000,n))].mean(axis=1),[.025,.975])
                res=dict(scorer=scorer,cut=key,stratum=tag,n=n,**means(cases,' '.join(risks)),
                       delta=deltas.mean(),lo=lo,hi=hi,improved=int((deltas>1e-10).sum()),worse=int((deltas< -1e-10).sum()))
                if tag in ('all','single') and key in ('k5','t256'):print(res)
                summary.append(res)
    save('pointwise_risks',by_case);save('pointwise_summary',summary)
if __name__=='__main__':
    exhaustive()
    if '--test' not in sys.argv:run()
