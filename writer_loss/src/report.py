from views import *
from preserve import tag,policies
def results(mode,wave):
    rows=[];cases=[];lifes=[]
    names=[tag(m,r) for m,r in policies(wave)]
    costs={v['arm']:v for v in readcsv(D/'tables/report/maintenance.csv')}
    for h in TEST:
        for k in names:
            doc=gzread(f'out/{mode}/{h}/{k}.gz');m=channels(k)
            for r in doc[0]:
                gen=sum(int(costs[a]['gen_tokens']) for a in m);r['generator']=gen/202
                r['maint']=gen/202+r['ver_tokens']/r['updates']
                r['ratio']=r['full']/r['tokens']*1000;rows.append(r)
            for r in doc[1:]:
                cases.append(dict(h=h,k=k,q=r[0],kind=r[1],cat=r[2],first=r[3],status=r[4],full=r[4][0],b256=r[4][7],frac=r[5][7],cost256=r[7][6]))
            lifes.extend(gzread(f'out/lifetime/{h}/{k}.gz'))
    table(f'tables/{mode}_hist.csv',rows);table(f'tables/{mode}_queries.csv',cases)
    table('tables/life.csv',lifes)
    groups=group(rows,'method kind')
    summary=[]
    for (k,kind),g in groups.items():
        x=dict(method=k,kind=kind,**{m:avg(g,m) for m in list(g[0])[5:]})
        summary.append(x)
    good=[r for r in summary if r['kind']=='positive']
    for x in summary:
        for key,fields in [('text',['tokens']),('bytes',['deployed']),('trade',['tokens','deployed','maint'])]:
            def dominate(v):
                d=[v[q]-x[q] for q in fields]+[x[q]-v[q] for q in ['full','b256']]
                return max(d)<1e-8 and min(d)<-1e-8
            x['front_'+key]=int(not any(map(dominate,good))) if x['kind']=='positive' else -1
    table(f'tables/{mode}.csv',summary)
    data=group([r for r in cases if r['kind']=='positive'],'k h')
    stats=[];switch=[]
    for r in good:
        k=r['method']
        a,_,cap=k.partition('-')
        comp=['E0','Atomic','E1-50','E3-50','E5R-50','shuffle-50','novel-50','E2-50','AtomExtra-50','Mass-50','Long-50','Unpriced-50','E4-50','Absent-50','E3A-50']
        if cap:comp+=['E1-'+cap,'shuffle-'+cap,'novel-'+cap,'E3-'+cap,'E2A-'+cap,'E2-'+cap]
        for ref in dict.fromkeys(comp):
            if ref not in names or ref==k:continue
            g=groups[k,'positive'];b=groups[ref,'positive']
            assert [t['h'] for t in g]==[t['h'] for t in b]==TEST
            for metric in ['full','b256','tokens','acq','frac_full','k5','b128','b512','b1000','conflict']:
                dd=np.array([r1[metric]-r0[metric] for r1,r0 in zip(g,b)])
                stats.append(dict(method=k,ref=ref,metric=metric,**boot(dd)))
        if 'E0' not in names:continue
        for h in TEST:
            base=data['E0',h];cur=data[k,h];assert [r['q'] for r in base]==[r['q'] for r in cur]
            switch.append(dict(h=h,method=k,**{key+'_'+metric:sum(fn(x[metric]=='E',y[metric]=='E') for x,y in zip(base,cur)) for metric in ['full','b256'] for key,fn in [('gain',lambda b,c:c and not b),('loss',lambda b,c:b and not c)]}))
    table(f'tables/{mode}_paired.csv',stats);table(f'tables/{mode}_switch.csv',switch)
    for r in good:print(r['method'],*[round(r[k],2) for k in 'tokens full b256 acq maint'.split()])
def latency():
    out=[]
    for p in sorted(Path('gpu/score').glob('*/*.json.gz')):
        with gzip.open(p,'rt') as f:d=json.load(f)
        for k,items in d['live'].items():
            method=k[:-5];audit={r[0]:r for r in gzread(f'out/pair/{p.name.split(".")[0]}/{method}.gz')[1:]}
            for r in items:
                w=audit.get(r['q'])
                out.append(dict(h=p.name.split('.')[0],method=method,ms=r['ms'],index=r['load_ms'],q=r['q'],ce=d['count'][k],peak=r['peak'],same=int(r['first']==w[-1][:w[6][6]]) if w else -1))
    table('tables/live.csv',out)
    z=[]
    for (k,),a in group(out,'method').items():
        z.append(dict(method=k,n=len(a),median=np.median([r['ms'] for r in a]),p95=np.percentile([r['ms'] for r in a],95),index=avg(a,'index'),ce=avg(a,'ce'),peak=max(r['peak'] for r in a),mismatch=sum(r['same']==0 for r in a)))
    table('tables/live_summary.csv',z)
if __name__=='__main__':
    results(*sys.argv[1:])
    if sys.argv[1]=='pair':latency()
