"""Post-ranking stratification of experimental exposures."""
from analytic import *
def crossover():
    measures=['siblings','same_ahead','other_ahead','rank','k5','t256']
    deltas=[];obs=[]
    for j,lab,x,status in classified('test'):
        if status!='eligible' or len(lab['marked'])!=1:continue
        sh=load(f'runs/shape/{j}.json')
        with np.load(f'runs/mixed/{j}.npz') as y:
            pos=y['pos'].astype(int);cuts=y['cuts'];assign=y['assign']
        s,t=marks(lab,x['order'])[0][0]
        off=np.cumsum([0]+sh['blocks']);k=off[s]+t
        rep=np.arange(pos.shape[1]);result=[]
        for mode in [0,1]:
            # independent when environment 0 is untreated, otherwise take its complement
            env=(assign[s]!=mode).astype(int)
            v=pos[env,rep];sign=np.sign(v[:,k]);rank=np.abs(v[:,k])
            selected=v*sign[:,None];neighbors=selected[:,off[s]:off[s+1]]
            ahead=((neighbors>0)&(neighbors<rank[:,None])).sum(1)
            n=(neighbors>0).sum(1)-1
            capped=cuts[env,rep,(sign<0).astype(int)]>=rank
            if mode:assert np.all(n==sh['blocks'][s]-1)
            result.append(np.stack((n,ahead,rank-1-ahead,rank,rank<=5,capped),axis=1))
        deltas.append(result)
        for k,row in enumerate(result):
            obs.append(dict(case=j,arm=['independent','session'][k],**dict(zip(measures,row.mean(axis=0)))))
    arr=np.array(deltas,dtype=float)
    assert arr.shape==(165,2,64,len(measures))
    # Singletons have exactly equal conditional survival by construction.
    dif=arr[:,1]-arr[:,0]
    groups=arr.mean(axis=(0,2));seed_se=dif.mean(axis=0).std(axis=0,ddof=1)/8
    pair_dif=dif.mean(axis=1)
    rng=np.random.default_rng(3721)
    w=rng.multinomial(len(obs)//2,[1/165]*165,size=4000)
    lo,hi=np.quantile(w@pair_dif/165,[.025,.975],axis=0)
    save('mixed_history',obs)
    summary=[]
    for u,name in enumerate(measures):
        row=dict(metric=name,n=165,independent=groups[0,u],session=groups[1,u],delta=groups[1,u]-groups[0,u],lo=lo[u],hi=hi[u],seed_se=seed_se[u])
        summary.append(row);print(name,*[round(float(v),5) for v in list(row.values())[2:]])
    save('mixed_summary',summary)
if __name__=='__main__':crossover()
