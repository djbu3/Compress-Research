from replay import *
from admit import prefix
def audit(h,a,c,p):
    all0=c==0
    tr=read(D/'chron'/h/(a+'_all.json')) if all0 else construct(h,a,c,p,0)
    time={};prev='';cnt=0
    for step in tr:
        assert sha(prev)==step['prior'] and step['sha']==sha(step['state']) and memory.tokens(step['state'])==step['tokens']
        if c:assert step['tokens']<=c
        prev=step['state']
        s=view(h,a,p,[step])
        with contextlib.chdir(D):status=judge.fullstatus(s)
        for i,k in status.items():time[i]=time.get(i,'')+k
        cnt+=1
    assert len(time)==len(status)
    z=[dict(h=h,arm=a,policy=p,cap=c,q=i,first=cnt-len(v)+1,trace=v) for i,v in time.items()]
    t=list(time.values());first=[v for v in t if len(v)>1 and v[0]=='E']
    stat=dict(h=h,arm=a,policy=p,cap=c,steps=cnt,n=len(t),acq=pct([v[0]=='E' for v in t]),never=pct(['E' not in v for v in t]),
              lost=pct(['E' in v and v[-1]!='E' for v in t]),clash=pct([v[-1]=='C' for v in t]),late=pct([v[0]!='E' and v[-1]=='E' for v in t]),
              retained=pct([v[-1]=='E' for v in first]),unbroken=pct([set(v)=={'E'} for v in first]),old_n=len(first),full=pct([v[-1]=='E' for v in t]))
    if c:
        check=readcsv(f'tables/hold/parts/{h}_{a}_{c}_{p}.csv')[0]
        assert abs(stat['full']-float(check['full']))<1e-8
    return z,stat
def run():
    out=[];codec=[];zs=[]
    for h in TEST:
        for a in ('event','atom','raw'):
            text=endpoints(h,a)['memory'];lines=memory.unpack(text);encoded=prefix(lines)
            assert lines==restore(encoded)
            codec.append(dict(h=h,arm=a,before=memory.tokens(text),after=memory.tokens(encoded),bytes_before=len(text.encode()),bytes_after=len(encoded.encode()),saving=100*(1-memory.tokens(encoded)/memory.tokens(text))))
            for c in [0]+CAPS:
                modes=['all'] if c==0 else ['diverse','density']+(['neighbor','joint','signed','prefix'] if a=='event' else [])
                for p in modes:
                    dst=Path('tables/lifetime')/f'{h}_{a}_{p}_{c}.gz'
                    if not dst.exists():dumpgz(dst,audit(h,a,c,p))
                    z,v=gzrows(dst);out.append(v);zs+=z
            log(h,a,len(out))
    table('tables/lifetime.csv',zs);table('tables/life_hist.csv',out);table('tables/prefix_roundtrip.csv',codec)
    table('tables/life.csv',[dict(arm=a,policy=p,cap=c,**{k:np.mean([r[k] for r in g]) for k in list(out[0])[6:]}) for (a,p,c),g in group(out,'arm policy cap').items()])
if __name__=='__main__':run()
