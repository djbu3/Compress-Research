"""Frozen pointwise document keys or BM25 top 32 + CE, no reference inputs."""
import json
from views import D,records,gzsave,gzread,log,TEST,DEV,spans,Path,BASE,np,read,sha,lru_cache
from policies import shortlist,flatten
@lru_cache(3)
def query(h):return read(BASE/'queries'/('conv-'+h+'.json'))
@lru_cache(2)
def key_lookup(h):
    enc=np.load(D/'emb'/('test' if h in TEST else 'dev')/h/'e5.npz')
    vec={}
    for arm in ('raw','atom_all','event_all'):
        xs=read(D/'snap'/h/(arm+'.json'))['records'];v=enc[arm+'__one']
        for t,z in zip(xs,v):vec[t]=z
    return enc['Q'],vec
def dense(h,x):
    q,allkeys=key_lookup(h);keys=np.stack([allkeys[v] for v in x])
    return spans.order(q@keys.astype('f').T),keys.nbytes
@lru_cache(2)
def old(h):
    reg='dev' if h in DEV else 'test'
    data=np.load(D/'emb'/reg/h/'ext.npz')
    pairs={}
    for n in ('raw','atom_all','event_all'):
        x=read(D/'snap'/h/(n+'.json'))['records']
        text=[spans.visible(x,b,'pair') for b in spans.groups(x,'pair')]
        y=data[n+'__pair']
        for j,z in enumerate(y):
            for i in np.where(z>-1000)[0]:
                pairs[j,text[i]]=float(z[i])
    return pairs
def unit(h,x):
    g=spans.groups(x,'pair')
    pairs=[spans.visible(x,b,'pair') for b in g]
    raw=spans.lexical(spans.invindex(pairs),query(h))
    return pairs,g,raw,spans.order(raw)[:,:32]
def project(h,names,tag):
    known=old(h);todo={};hits=0;n=0;live={}
    for k in names:
        x=records(h,k);v,g,lex,z=unit(h,x)
        if k.endswith('-50') or k in ('E0','Raw','Atomic','E2-all','E2A-all'):live[k]=x
        for j,row in enumerate(z):
            for i in row:
                n+=1;b=(j,v[i])
                if b in known:hits+=1
                else:todo.setdefault(b,len(todo))
    path=Path('gpu/ce_jobs')/tag/(h+'.gz')
    payload=dict(h=h,arms=live,q=query(h),missing=list(todo),logical=n,hits=hits,names=names)
    if path.exists():
        assert gzread(path)[0]==json.loads(json.dumps(payload))
    else:gzsave(path,[payload])
    log('CE',h,len(names),n,hits,len(todo))
def added(h,tag):
    key=f'{tag}/{h}'
    pkg=Path('gpu/ce_jobs/'+key+'.gz')
    j=gzread(pkg)[0]
    cached=np.load('gpu/score/'+key+'.npz')
    assert str(cached['sha'])==sha(pkg.read_bytes())
    assert len(cached['y'])==len(j['missing'])
    result=old(h).copy()
    result.update({tuple(r):float(s) for r,s in zip(j['missing'],cached['y'])})
    return result
def rerank(h,x,lookup):
    v,g,lex,z=unit(h,x)
    y=np.full_like(lex,-1e4)
    for j,row in enumerate(z):y[j,row]=[lookup[j,v[i]] for i in row]
    return flatten(spans.order(shortlist(y,z,lex)),g,len(x)),0
