from analytic import *
from rank import K,B
from precision import R
CUT=['full']+['k'+str(k) for k in K]+['t'+str(t) for t in B]
def prep():
    rows=[];profile=[];deltas=defaultdict(list)
    for j,lab,x,status in classified('test'):
        if status!='eligible':continue
        sh=load(f'runs/shape/{j}.json')
        with np.load(f'runs/antithetic/{j}.npz') as z:pos=z['pos'];stops=z['stops']
        m,target=marks(lab,x['order']);n=len(m);d=len({s for s,_ in m})
        offsets=np.cumsum([0]+sh['blocks'])
        idx=np.array([int(offsets[s])+t for s,t in m])
        chosen=pos[:,:,:,idx]
        hits=((chosen.max(axis=-1)[...,None]<=stops)&(chosen.min(axis=-1)[...,None]>0))
        ses=np.ones_like(hits)
        for s in target:
            entries=pos[:,:,:,offsets[s]:offsets[s+1]]
            first=np.where(entries==0,65535,entries).min(-1)
            ses&=first[...,None]<=stops
        if n==1:
            s,t=m[0]
            y=chosen[...,0]
            neighbors=pos[:,:,:,offsets[s]:offsets[s+1]]
            ahead=((neighbors>0)&(neighbors<y[...,None])).sum(-1)
            siblings=(neighbors>0).sum(-1)-1
            assert np.all((y>0).sum(axis=(1,2))==R)
            for k,arm in enumerate(['independent','session']):
                at=y[k]>0
                prof=dict(case=j,arm=arm,length=sh['blocks'][s],held=int(at.sum()),
                         siblings=siblings[k][at].mean(),same_ahead=ahead[k][at].mean(),
                         other_ahead=(y[k]-1-ahead[k])[at].mean(),same_top5=((neighbors[k]>0)&(neighbors[k]<=5)&(neighbors[k]<y[k,...,None])).sum(-1)[at].mean(),
                         t256=hits[k,...,7][at].mean(),k5=hits[k,...,3][at].mean())
                profile.append(prof)
        for metric,a in [('marked',hits),('sessions',ses)]:
            for u,cut in enumerate(CUT):
                q=a[...,u].mean(axis=2)
                deltas[j,metric,cut]=q[1]-q[0]
                i,w=q.mean(axis=1)
                rows.append(dict(case=j,r=n,d=d,metric=metric,cut=cut,independent=i,session=w,delta=w-i))
    save('replicated_case',rows);save('replicated_neighbors',profile)
    rng=np.random.default_rng(3721)
    summary=[]
    for (metric,cut),g in group(rows,'metric cut'):
        for name,sub in [('all',g),('r=d',[v for v in g if v['r']==v['d']]),
                         ('r>d',[v for v in g if v['r']>v['d']]),('r=1',[v for v in g if v['r']==1])]:
            x=np.array([deltas[v['case'],metric,cut] for v in sub])
            # 4000 marginal bootstrap over paired histories. Replicates are averaged within each case first.
            vals,wt=np.unique(x.mean(axis=1),return_counts=True)
            bt=rng.multinomial(len(sub),wt/len(sub),size=4000)@vals/len(sub)
            lo,hi=np.quantile(bt,[.025,.975])
            summary.append(dict(metric=metric,cut=cut,stratum=name,n=len(sub),**means(sub,'independent session delta'),lo=lo,hi=hi,seed_SE=np.std(x.mean(axis=0),ddof=1)/R**.5))
    save('replicated_summary',summary)
    data={k:{r['case']:r for r in g} for (k,),g in group(profile,'arm')}
    keys=sorted(data['session'])
    audit=[]
    for key in ['length','siblings','same_ahead','other_ahead','same_top5','t256','k5']:
        a=np.array([data['independent'][j][key] for j in keys]);b=np.array([data['session'][j][key] for j in keys])
        lo,hi=np.quantile(rng.choice(b-a,(4000,len(keys))).mean(1),[.025,.975])
        audit.append(dict(metric=key,n=len(keys),independent=a.mean(),session=b.mean(),delta=(b-a).mean(),lo=lo,hi=hi))
    save('replicated_crowding',audit)
    print('Generated',len(rows),'paired rows and',len(profile),'singleton diagnostics')
if __name__=='__main__':prep()
