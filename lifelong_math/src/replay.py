from envstudy import *
from admit import update,restore
from functools import lru_cache
CAPS=[1000,1500,3000,6000]
REF=['density','detail','diverse','fifo','old']
NEW=['day','neighbor','overlap','linear','joint','signed','permuted','prefix']
@lru_cache(4)
def stream(h,arm):
    with contextlib.chdir(D):return [(k,cur) for k,cur,w in memory.stream(h,arm)]
def key(h,a,k,p,seed):return f'{h}/{a}/{p}_{k}_{seed}'
def construct(h,a,C,mode,seed):
    path=Path('runs',key(h,a,C,mode,seed)+'.gz')
    if path.exists():return gzrows(path)
    prev='';rs=[]
    if mode in REF and h!='41' and C:
        cached=read(D/'chron'/h/f'{a}_{mode}{C}.json')
        return cached
    for k,batch in stream(h,a):
        t0=now();s=update(prev,batch,C,mode,seed);t1=now()
        n=memory.tokens(s);assert not C or n<=C
        rs.append(dict(step=k,state=s,prior=sha(prev),sha=sha(s),tokens=n,text_bytes=len(s.encode()),t_ms=1000*(t1-t0),changes=s!=prev))
        prev=s
    dumpgz(path,rs);return rs
@lru_cache(4)
def keys(h,a,m):
    cohort='dev' if h in DEV else 'test' if h in TEST else 'pilot'
    q=np.load(D/'emb'/cohort/h/(m+'.npz'))
    return q['Q'],q[('raw' if a=='raw' else a+'_all')+'__one']
@lru_cache(4)
def root(h,a):
    s=endpoints(h,a);return {t:i for i,t in enumerate(s['records'])}
def view(h,a,mode,trace):
    s=trace[-1]
    lines=(restore if mode=='prefix' else memory.unpack)(s['state'])
    return dict(h=h,step=s['step'],base=a,arm=a+'_'+mode,records=memory.passages(lines))
def grade_delivery(h,a,C,mode,seed,tr,models,folder,keep):
    s=view(h,a,mode,tr);x=s['records'];q=qs(h);J=root(h,a)
    cost=np.array([memory.tokens(t+'\n') for t in x],int)
    idx=np.array([J[t] for t in x],int)
    t0=now()
    if x:bm=spans.lexical(spans.invindex(x),q)
    else:bm=np.zeros((len(q),0),'f')
    elapsed=now()-t0
    info=reviewed(s);rs=[];snap=tr[-1]
    for ranker in models:
        if ranker=='bm25':sz=0;v=bm;ex=elapsed
        else:
            name='mini' if ranker=='hy' else 'e5'
            Q,V=keys(h,a,name)
            t0=now();deploy=V[idx];v=Q@deploy.astype('f').T
            if ranker=='hy' and x:v=norm(v)+norm(bm)
            sz=deploy.nbytes;ex=now()-t0+(elapsed if ranker=='hy' else 0)
        t0=now();order=spans.order(v)
        excl=(ex+now()-t0)*1e6/len(q)
        result=judge.answers(info,order,cost)
        if keep:
            path=Path('audit',folder,key(h,a,C,mode,seed)+'_'+ranker+'.gz')
            dumpgz(path,([*rec,order[rec[0],:max(rec[6])].tolist()] for rec in result))
        for kind in ['positive','negative']:
            samples=[r for r in result if r[1]==kind];n=len(samples)
            if not n:continue
            y=np.array([[u=='E' for u in r[4]] for r in samples]);b=y[:,7];full=y[:,0]
            rs.append(dict(h=h,arm=a,cap=C,policy=mode,seed=seed,ranker=ranker,kind=kind,n=n,tokens=snap['tokens'],body=snap['text_bytes'],key=sz,deploy=snap['text_bytes']+sz,rows=len(x),
             update_ms=np.mean([k['t_ms'] for k in tr]),rank_us=excl,stored=sum(full),miss=sum(full&~b),partial=sum(0<r[5][7]<1 for r in samples),clash=sum(r[4][0]=='C' for r in samples),frac256=pct([r[5][7] for r in samples]),**dict(zip(CUTS,y.mean(0)*100))))
    return rs
def summaries(folder):
    rootdir=Path('tables',folder)
    ts=sum((readcsv(p) for p in sorted((rootdir/'parts').glob('*.csv'))),[])
    table(rootdir/'by_history.csv',ts);out=[]
    for (a,c,p,m,k),rs in group(ts,'arm cap policy ranker kind').items():
        out.append(dict(arm=a,cap=c,policy=p,ranker=m,kind=k,H=len({r['h'] for r in rs}),seeds=len({r['seed'] for r in rs}),**{k:np.mean([float(s[k]) for s in rs]) for k in ['tokens','body','key','deploy','rows','update_ms','rank_us','stored','miss','partial','clash','frac256']+CUTS}))
    table(rootdir/'summary.csv',out)
def launch(folder,cohort,arms,policies,caps,models,seeds,keep=True):
    for h in ids(cohort):
        for a in arms.split(','):
            for c in caps:
                for p in policies:
                    dst=Path('tables',folder,'parts',f'{h}_{a}_{c}_{p}.csv')
                    if dst.exists() and len(readcsv(dst))==2*len(models)*len(seeds):continue
                    t0=now();zs=[]
                    for seed in seeds:
                        tr=construct(h,a,c,p,seed)
                        zs+=grade_delivery(h,a,c,p,seed,tr,models,folder,keep)
                    table(dst,zs);log(folder,h,a,c,p,round(now()-t0,2))
    summaries(folder)
if __name__=='__main__':
    k=sys.argv[1]
    if k=='pilot':launch(k,k,'raw,event',REF+NEW,[1000],['bm25'],[0])
    if k=='dev':launch(k,k,'event',REF+NEW,CAPS,['hy','e5','bm25'],[0])
    if k=='hold':
        policies=read('design/selected.json')['policies']
        launch(k,'test','event,raw,atom',policies,CAPS,['hy','e5','bm25'],[0])
    if k=='thin':
        launch(k,'test','raw,event',['random','cluster'],CAPS,['hy'],range(101,113),False)
