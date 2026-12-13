from envstudy import *
from pgf import risks,flatten
def article_state(ctx):
    names=ctx['title'];records=[];part=[];where={}
    if len(set(names))!=len(names):return None
    for name,text in zip(names,ctx['sentences']):
        for pos,s in enumerate(text):
            where[name,pos]=len(records);records.append(' '.join((name+' | '+s).split()));part.append(name)
    return records,part,where
def local_order(records,q):
    terms=set(words(q));values=[]
    for t in records:
        counts=collections.Counter(words(t))
        values.append(sum(2.5*counts[k]/(1.5+counts[k]) for k in sorted(terms) if counts[k]))
    return spans.order(np.array([values]))[0].tolist()
def thin(records,part,policy,seed):
    groups=list(dict.fromkeys(part));rng=np.random.default_rng(seed)
    u=rng.integers(0,2,len(records) if policy=='iid' else len(groups))
    take=u if policy=='iid' else [u[groups.index(g)] for g in part]
    return [[(i,s) for i,(s,x) in enumerate(zip(records,take)) if x==b] for b in [0,1]]
def query(records,q):
    if not records:return []
    return spans.order(spans.lexical(spans.invindex(records),[q]))[0].tolist()
def bm(records,part,q,prices,j):
    draws=[];t=now()
    for k in ('iid','shared'):
        for v,keep in enumerate(thin(records,part,k,9391+j)):
            pos=[u for u,x in keep];text=[x for u,x in keep]
            ranked=[pos[i] for i in query(text,q)]
            counts=np.cumsum([prices[t] for t in ranked])
            take=ranked[:np.searchsorted(counts,256,side='right')]
            draws.append((k,v,pos,take))
    return draws,now()-t
def permprob(r,sizes):
    # Weighted count of ways to allocate r uniformly located required sentences into fixed groups.
    v=[1.]+[0.]*r
    for z in sizes:
        v=[v[k]+.5*sum(math.comb(z,i)*v[k-i] for i in range(1,min(z,k)+1)) for k in range(r+1)]
    return v[r]/math.comb(sum(sizes),r)
def experiment():
    out=Path('tables/hotpot');out.mkdir(exist_ok=True,parents=True)
    streams=[map(json.loads,open('resources/'+s+'.jsonl')) for s in ['context','question','supporting_facts']]
    chunk=[];errors=[];start=now()
    for j,(ctx,q,ref) in enumerate(zip(*streams,strict=True)):
        dst=out/(str(j//250)+'.gz')
        if dst.exists():continue
        state=article_state(ctx)
        bad='title collision' if state is None else ''
        if state:
            x,part,where=state
            labels=list(zip(ref['title'],ref['sent_id']))
            if not labels or any(k not in where for k in labels):bad='missing support'
        if bad:chunk.append(dict(j=j,bad=bad))
        else:
            order=local_order(x,q);cost=[memory.tokens(s+'\n') for s in x]
            draws,secs=bm(x,part,q,cost,j)
            req={where[k] for k in labels}
            meta,vals=risks(order,req,part,cost)
            row=flatten(meta,vals);r=meta['r'];d=meta['d']
            row.update(j=j,bad='',n=len(x),size=sum(cost),perm=permprob(r,list(collections.Counter(part).values())),any_iid=1-.5**r,any_shared=1-.5**d,t_ms=secs*250.)
            for k,v,pos,take in draws:
                row[f'{k}{v}stored']=int(req<=set(pos));row[f'{k}{v}complete']=int(req<=set(take));row[f'{k}{v}retrieve']=take
            chunk.append(row)
        if j%250==249 or j==7404:
            dumpgz(dst,chunk);chunk=[];log(j,now()-start)
    rows=sum([gzrows(p) for p in sorted(out.glob('*.gz'))],[]);assert len(rows)==7405
    table('tables/hotpot_exclusions.csv',[r for r in rows if r['bad']])
    samples=[r for r in rows if not r['bad']];agg=[]
    for k,g in [('all',samples),('repeated',[t for t in samples if t['r']>t['d']]),('distinct',[t for t in samples if t['r']==t['d']])]:
        for cut in CUTS+['dynamic_storage','dynamic256','or','perm']:
            if cut in CUTS:
                a=np.array([s['independent_'+cut] for s in g]);b=np.array([s['shared_'+cut] for s in g])
            elif cut=='or':a=np.array([s['any_iid'] for s in g]);b=np.array([s['any_shared'] for s in g])
            elif cut=='perm':a=np.array([s['perm'] for s in g]);b=np.array([s['shared_full'] for s in g])
            else:
                f='stored' if cut=='dynamic_storage' else 'complete'
                a,b=[np.array([.5*(s[m+'0'+f]+s[m+'1'+f]) for s in g]) for m in ['iid','shared']]
            x=(b-a)*100
            rng=np.random.default_rng(971)
            means=np.concatenate([x[rng.integers(0,len(x),size=(100,len(x)))].mean(1) for _ in range(20)])
            agg.append(dict(group=k,cut=cut,n=len(g),independent=100*a.mean(),shared=100*b.mean(),diff=x.mean(),lo=np.percentile(means,2.5),hi=np.percentile(means,97.5),**{m:100*np.mean([t[m+'_'+cut] for t in g]) if cut in CUTS else '' for m in ['survival','forced','background']}))
    table('tables/hotpot_summary.csv',agg);log('valid',len(samples),'ms',np.mean([r['t_ms'] for r in samples]))
if __name__=='__main__':experiment()
