"""Orchestrate visibility and grade. No paths or evaluation data flow into rank.py or store.py."""
from time import perf_counter as now
from pathlib import Path
from itertools import chain,product
import gzip,json,sys,hashlib,resource,random
import numpy as np
import world,store,rank
B=(48,80,128,256)
K=(1,3,5,10,20)
CATS=('one','multi','time','open')
def dump(path,v):
    p=Path(path);p.parent.mkdir(exist_ok=True,parents=True);q=p.with_suffix('.tmp')
    q.write_text(json.dumps(v,sort_keys=True,allow_nan=False,separators=(',',':')));q.replace(p)
def read(path):return json.loads(Path(path).read_text())
def sha(x):return hashlib.sha256(x.encode() if isinstance(x,str) else x).hexdigest()
def writegz(path,v):
    p=Path(path);p.parent.mkdir(exist_ok=True,parents=True)
    q=p.with_suffix('.tmp');q.write_bytes(gzip.compress(json.dumps(v,allow_nan=False,separators=(',',':')).encode(),mtime=0));q.replace(p)
def gz(path):return json.loads(gzip.decompress(Path(path).read_bytes()))
def block(stage='dev',part=0,final=False):
    assert 0<=part<20
    if stage=='final' and not final:raise ValueError('closed holdout')
    n,seed={'tiny':(1,1101),'gate':(2,1150),'train':(4,10),'dev':(4,2000),'rep':(4,4000),'final':(4,8000)}[stage]
    families=world.FINAL if stage=='final' else world.DEV
    return [(seed+i+part*40,families[i%2]) for i in range(n)]
def encode(sessions,kind='atomic',text=True):
    trace=[];state='';prior='';t0=now();work=0
    for s in sessions:
        visible=[world.render(f) for f in s] if text else s
        a=now();state=store.update(state,visible,kind);blob=store.binary(state);work+=now()-a
        assert store.plain(blob)==state
        trace.append([len(blob),store.count(state),sha(state)])
    begin=now();x=store.load(store.plain(blob),kind);load_ms=(now()-begin)*1000
    return x,dict(tokens=trace[-1][1],bytes=len(blob),utf8=len(state.encode()),write=work*1e3,load=load_ms,build_debug=(now()-t0)*1e3,steps=trace)
def witnesses(docs):
    by={}
    for i,d in enumerate(docs):
        for s in d.splitlines():by.setdefault(world.parse(s),set()).add(i)
    return by
def reference(by,paths,cost):
    # Offline only. Enumerate every covering choice for each complete path.
    routes=[]
    for path in paths:
        options=[by.get(f,set()) for f in path]
        for rows in product(*options):
            sel=set(rows);routes.append((sum(int(cost[j]) for j in sel),len(sel)))
    return min((r[0] for r in routes),default=10**7),min((r[1] for r in routes),default=10**7)
def grade(order,paths,by,cost):
    n=len(order)
    assert len(cost)==n and np.array_equal(np.sort(order),np.arange(n))
    inv=np.empty(n,int);inv[order]=np.arange(n)
    spent=np.cumsum(cost[order])
    levels=[[min((int(inv[j]) for j in by.get(f,())),default=n) for f in path] for path in paths]
    size=min(max(z) for z in levels)+1
    needed=int(spent[size-1]) if size<=n else 10**7
    b=int(np.searchsorted(spent,80,side='right'))
    frac=max(sum(v<b for v in z)/len(z) for z in levels)
    return dict(full=int(size<=n),need=needed,size=size,frac=frac,spent=int(spent[b-1]) if b else 0,
        **{'b'+str(x):int(needed<=x) for x in B},**{'k'+str(x):int(size<=min(n,x)) for x in K})
def inputs(seed,family,variant='plain'):
    s,g=world.make(seed,family)
    if variant=='paraphrase':
        g=[(world.rephrase(t,seed+j),c,p,a) for j,(t,c,p,a) in enumerate(g)]
    return s,g
def build(sessions,kind):
    store.count.cache_clear()
    d,m=encode(sessions,kind)
    if not d:raise ValueError('empty')
    t=now();c=[store.count(s) for s in d];I=rank.Index(d,c);m['index']=(now()-t)*1e3
    return I,m
def run_one(seed,family,kind,key,variant='plain',engine=None,source=None,prepare=None):
    s,g=source or inputs(seed,family,variant)
    I,m=build(s,kind);docs=I.docs;cost=np.array([store.count(x) for x in docs]);cost.setflags(write=False)
    before=now()
    if prepare is not None:prepare(I)
    m['index']+=1000*(now()-before)
    by=witnesses(docs);truth=set(chain.from_iterable(s))
    if kind not in ('swap','flip','assert'):assert not set(by)-truth
    m.update(history=family+str(seed),records=len(docs),facts=len(truth),pres=len(truth.intersection(by))/len(truth),
        invented=len(set(by)-truth),seed=seed,family=family)
    out=[];elapsed=0.
    for j,(text,cat,paths,answer) in enumerate(g):
        t0=now()
        q,v=I.query(text)
        if engine is not None:order=engine(key,q,v,I,text)
        elif key=='schema':order=rank.symbolic(text,I,v)
        else:order=rank.baseline(key,q,v,I,text)
        elapsed+=now()-t0
        assert I.docs==docs and np.array_equal(I.c,cost)
        z=grade(order,paths,by,cost)
        lb,k=reference(by,paths,cost)
        assert lb<=z['need'] or z['need']==10**7
        z.update(oracle=int(lb<=80),floor=lb,oraclek=k,cat=cat,i=j,top=list(map(int,order[:20])))
        out.append(z)
    m['search']=elapsed*1000/len(g)
    for c in CATS:
        m[c]=float(np.mean([v['b80'] for v in out if v['cat']==c]))
        m['o_'+c]=float(np.mean([v['oracle'] for v in out if v['cat']==c]))
    for k in ('b48','b80','b128','b256','full','k1','k3','k5','k10','k20','oracle','frac','spent'):
        m[k]=float(np.mean([v[k] for v in out]))
    m['items']=out
    return m
def summary(r):
    return {k:float(np.mean([v[k] for v in r])) for k in r[0] if k not in ['seed','items','steps','family','history']}
def run(blocks,kind,key,variant='plain',**kwargs):
    a=now()
    rows=[run_one(s,h,kind,key,variant,**kwargs) for s,h in blocks]
    return dict(method=key,kind=kind,variant=variant,rows=rows,seconds=now()-a,peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,mean=summary(rows))
def show(r):
    print(r['kind'],r['method'],*[round(r['mean'][k],4) for k in ('pres','full','b80',*CATS,'o_multi','search')],round(r['seconds'],3))
if __name__=='__main__':
    for k in sys.argv[2:]:
        kind,key=k.split(':');r=run(block(sys.argv[1]),kind,key);show(r)
        writegz('scores/baselines/'+sys.argv[1]+'_'+kind+'_'+key+'.gz',r)
