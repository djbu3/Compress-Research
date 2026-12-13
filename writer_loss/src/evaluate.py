from preserve import policies,tag
from views import *
import search
def grade(h,k,mode,ce=None):
    dst=Path('out',mode,h,k+'.gz')
    if dst.exists():return gzread(dst)[0]
    x=records(h,k);tr=trace(h,k)
    if k in ('E0','Raw','Atomic'):
        assert x==original(h,channels(k)[0])[0]
    prices=np.array([memory.tokens(a+'\n') for a in x],int)
    start=now()
    rank,sz=search.dense(h,x) if mode=='dense' else search.rerank(h,x,ce)
    t0=now()
    info=cases(h,k,x)
    z=judge.answers(info,rank,prices)
    end=now()
    hist=Path('out','lifetime',h,k+'.gz')
    if not hist.exists():gzsave(hist,lifetime(h,k,x,info,tr))
    route=gzread(hist)
    assert all(r['trace'][-1]==u[4][0] for r,u in zip(route,[j for j in z if j[1]=='positive'],strict=True))
    old=[u for u in route if len(u['trace'])>1 and u['trace'][0]=='E']
    stat=dict(acq=pct([r['trace'][0]=='E' for r in route]),never=pct(['E' not in r['trace'] for r in route]),lost=pct(['E' in r['trace'] and r['trace'][-1]!='E' for r in route]),retained=pct([r['trace'][-1]=='E' for r in old]))
    rows=[]
    for kind in ['positive','negative']:
        r=[u for u in z if u[1]==kind]
        if not r:continue
        y=np.array([[c=='E' for c in u[4]] for u in r])
        m=tr[-1]
        rows.append(dict(h=h,method=k,rank=mode,kind=kind,n=len(r),tokens=m['tokens'],body=m['body'],packed=m['packed'],keys=sz,deployed=m['packed']+sz,added=sum(v['spent'] for v in tr),updates=len(tr),verify=sum(v['verify'] for v in tr),ver_tokens=sum(v['verify_tokens'] for v in tr),write_ms=avg(tr,'ms'),cached_ms=(t0-start)*1e3/len(rank),audit_ms=(end-t0)*1e3/len(rank),
            **{a:(b if kind=='positive' else -1) for a,b in stat.items()},conflict=pct([u[4][0]=='C' for u in r]),partial=pct([0<u[5][0]<1 for u in r]),frac_full=pct([u[5][0] for u in r]),frac256=pct([u[5][7] for u in r]),stored_miss=pct(y[:,0]&~y[:,7]),masked=pct(~y[:,0]&y[:,7]),**dict(zip(CUTS,y.mean(0)*100))))
    gzsave(dst,[rows]+[[*r,rank[r[0],:max(r[6])].tolist()] for r in z])
    return rows
def run(mode,wave,cohort):
    names=[tag(*p) for p in policies(wave)]
    for h in ids(cohort):
        if mode=='project':search.project(h,names,wave)
        else:
            ce=search.added(h,wave) if mode=='pair' else None
            for k in names:grade(h,k,mode,ce)
            log(mode,h,len(names))
if __name__=='__main__':run(*sys.argv[1:])
