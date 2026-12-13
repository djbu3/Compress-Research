"""Auxiliary diagnostics for learning, acquisition and evaluation uncertainty."""
from views import *
from metrics import quality,readlab
from preserve import policies,tag
def overlaps():
    out=[]
    for pair in [('E5','E5R'),('E5','E4'),('E5','E3'),('E3','Pre'),('E3','Long'),('Mass','MassRisk'),('Prop','Absent')]:
        for h in TEST:
            r1,r2=[trace(h,k+'-50') for k in pair]
            t,u=[{(v['t'],j) for v in r for j in v['selected']} for r in (r1,r2)]
            out.append(dict(method=pair[0],ref=pair[1],h=h,n=len(t),ref_n=len(u),common=len(t&u),union=len(t|u),diff=len(t^u),same_updates=sum(v['selected']==w['selected'] for v,w in zip(r1,r2)),updates=len(r1)))
    table('tables/jaccard.csv',out)
def audit():
    out=[]
    for p in ['early','late','atomrepair','primary']:
        f=Path(f'audit/{p}_scores.csv')
        if not f.exists():continue
        for (sample,),v in group(readcsv(f),'subset').items():
            out.append(dict(panel=p,subset=sample,n=len(v),agree=sum(int(r['agree']) for r in v),calc=sum(r['verdict']=='E' for r in v),reader=sum(r['second']=='E' for r in v),false_yes=sum(r['second']!='E' and r['verdict']=='E' for r in v),false_no=sum(r['second']=='E' and r['verdict']!='E' for r in v)))
    table('tables/audit.csv',out)
    scores=[]
    for kind in ['raw','atom']:
        z=readcsv('audit/'+kind+'_scores.csv')
        for key in 'MEN':
            t=[v for v in z if v['reader']==key]
            scores.append(dict(kind=kind,truth=key,n=len(t),**{a:sum(r['verifier']==a for r in t) for a in 'MEN'}))
    table('tables/confusion.csv',scores)
    p=readcsv('audit/graph_scores.csv')
    scores=[]
    for a,b in [('A','B'),('teacher','A'),('teacher','B')]:
        scores.append(dict(left=a,right=b,n=len(p),agreed=sum((v[a]=='E')==(v[b]=='E') for v in p),tp=sum(v[a]!='E' and v[b]!='E' for v in p),fp=sum(v[a]!='E' and v[b]=='E' for v in p),fn=sum(v[a]=='E' and v[b]!='E' for v in p)))
    table('tables/agreements.csv',scores)
def costs():
    out=[]
    for p in sorted(Path('gpu/score/all').glob('*.json.gz')):
        with gzip.open(p,'rt') as f:d=json.load(f)
        h=p.name.split('.')[0];j=gzread('gpu/ce_jobs/all/'+h+'.gz')[0]
        out.append(dict(h=h,logical=j['logical'],prior_hits=j['hits'],unique_new=len(j['missing']),live=sum(len(v) for v in d['live'].values()),live_tokens=sum(r['charge'] for v in d['live'].values() for r in v),**d['info']))
    table('tables/rerank_cost.csv',out)
def history():
    for mode in ('dense','pair'):
        f=Path('tables/'+mode+'_queries.csv')
        if not f.exists():continue
        z=readcsv(f)
        v=[r for r in z if r['kind']=='positive'];byarm=group(v,'k h')
        records=[]
        for (k,h),g in byarm.items():
            a=byarm['E0',h]
            lost=[(r,b) for r,b in zip(g,a,strict=True) if b['full']!='E']
            assert all(x['q']==y['q'] for x,y in lost)
            records.append(dict(h=h,k=k,misses=len(lost),fixed=sum(r['full']=='E' for r,b in lost),reached=sum(r['b256']==r['full']=='E' for r,b in lost),partial=sum(float(r['frac'])>0 for r,b in lost)))
        table('tables/'+mode+'_repair.csv',records)
if __name__=='__main__':overlaps();audit();costs();history()
