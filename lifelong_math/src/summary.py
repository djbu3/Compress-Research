from envstudy import *
def avg(g,k):return float(np.mean([float(r[k]) for r in g]))
def analysis():
    out=[];det=[]
    for stream,reference in [('dev','diverse'),('hold','diverse'),('thin','random')]:
        rows=[r for r in readcsv(f'tables/{stream}/by_history.csv') if r['kind']=='positive']
        members=group(rows,'arm cap policy ranker h')
        for (a,m,p),g in group(rows,'arm ranker policy').items():
            if stream=='dev' and a!='event':continue
            for cut in ['full','b256','k5','tokens','update_ms']:
                for c in ['avg','1000','1500','3000','6000']:
                    if stream=='dev' and c!='avg':continue
                    caps=['1000','1500','3000','6000'] if c=='avg' else [c]
                    comp=[reference]+(['linear'] if p in ['signed','joint','permuted'] else ['density'] if p in ['neighbor','prefix'] else [])
                    for ref in comp:
                        x,y=[np.array([np.mean([avg(members[a,z,b,m,h],cut) for z in caps]) for h in (DEV if stream=='dev' else TEST)]) for b in [ref,p]]
                        out.append(dict(phase=stream,arm=a,rank=m,cap=c,policy=p,ref=ref,cut=cut,base=x.mean(),value=y.mean(),**boot(y-x)))
    table('tables/effects.csv',out)
    r=readcsv('tables/checks.csv')
    for k,t in [*[(m[0],sub) for m,sub in group(r,'method').items()],('total',r)]:
        keep=[x for x in t if x['first']=='E'];check=[x for x in t if x['second']=='E']
        det.append(dict(method=k,n=len(t),first=len(keep),second=len(check),overlap=sum(x['second']=='E' for x in keep),diff=sum(int(x['agree'])==0 for x in t),exact=sum(x['first']==x['second'] for x in t)))
    table('tables/reader.csv',det)
    by=group(readcsv('tables/lifetime.csv'),'arm cap policy h')
    life=[]
    # At what step does the evidence first fail? Denominator always all eligible queries.
    for (a,c,p,h),g in by.items():
        stream={v['q']:v['trace'] for v in by[a,'0','all',h]}
        val=collections.Counter()
        for t in g:
            x=t['trace'];y=stream[t['q']];assert len(x)==len(y)
            k=('present' if x[-1]=='E' else 'earlier_only' if 'E' in x else 'writer_absent' if 'E' not in y else 'admission_failure')
            val[k]+=1
        life.append(dict(arm=a,cap=c,policy=p,h=h,n=len(g),**{k:100*val[k]/len(g) for k in ['writer_absent','admission_failure','earlier_only','present']}))
    table('tables/loss.csv',life)
    table('tables/loss_mean.csv',[dict(arm=a,cap=c,policy=p,**{k:avg(g,k) for k in list(life[0])[5:]}) for (a,c,p),g in group(life,'arm cap policy').items()])
def ce():
    rows=[r for h in TEST for r in readcsv(f'tables/capce/{h}.csv') if r['kind']=='positive']
    data=group(rows,'name unit h')
    out=[]
    for (name,),g in group(rows,'name').items():
        arm=name.split('-')[0];base='-'.join([arm,'diverse',name.split('-')[-1]])
        for cut in ['full','b256','k5','ce_tokens']:
            for u,v,ref in [('pair','one',name)]+([('pair','pair',base),('one','one',base)] if (base,'pair',TEST[0]) in data else []):
                x,y=[np.array([avg(data[n,b,h],cut) for h in TEST]) for n,b in [(ref,v),(name,u)]]
                out.append(dict(name=name,variant=u,reference=ref,base_unit=v,cut=cut,base=x.mean(),value=y.mean(),**boot(y-x)))
    table('tables/ce_effects.csv',out)
    # Matched strong representation contrasts, original fixed archive
    prior=readcsv('tables/prior_by_history.csv')
    out=[];base=group(prior,'arm rank cut h')
    for (a,m,k),g in group(prior,'arm rank cut').items():
        for b in ['raw_all','B1_F','event_all','atom_all']:
            if a==b or (b,m,k,TEST[0]) not in base:continue
            x,y=[np.array([avg(base[n,m,k,h],'rate') for h in TEST]) for n in [b,a]]
            out.append(dict(arm=a,rank=m,reference=b,cut=k,base=x.mean(),value=y.mean(),**boot(y-x)))
    table('tables/prior_effects.csv',out)
    tab=[]
    old={r['arm']:float(r['per_update']) for r in readcsv(D/'tables/report/maintenance.csv')}
    def add(name,r,rank,x,b,k,u,n,ce):
        t=dict(name=name,rank=rank,tokens=x,body=b,key=k,deploy=b+k,writer=u,ce=ce,dense_query=n,**{j:float(r[j]) for j in CUTS})
        t.update(full_per_1k=1000*t['full']/x,delivered_per_1k=1000*t['b256']/x)
        tab.append(t)
    for t in readcsv('tables/prior.csv'):
        a=t['arm']
        add(a,t,t['rank'],float(t['text']),float(t['body']),float(t['key']),float(t['maintenance']),int(float(t['key'])>0),float(t['ce']))
        if a=='raw_all':
            add('switch',t,t['rank'],float(t['alt_text']),float(t['wire_body']),float(t['key']),0.,int(float(t['key'])>0),float(t['ce']))
    for f in ('hold','thin'):
        for r in readcsv(f'tables/{f}/summary.csv'):
            if r['kind']=='positive':
                m=r['ranker']
                add('-'.join(r[k] for k in ['arm','policy','cap']),r,m,float(r['tokens']),float(r['body']),float(r['key']),old[r['arm']],int(m!='bm25'),0)
    for t in readcsv('tables/capce.csv'):
        if t['kind']=='positive':add(t['name'],t,'lex'+t['unit']+'32',float(t['tokens']),float(t['body']),0,old[t['name'].split('-')[0]],0,float(t['ce']))
    for name,cols in [('text',['tokens']),('bytes',['deploy']),('compute',['tokens','deploy','writer','ce','dense_query'])]:
        A=np.array([[r[k] for k in cols]+[-r['full'],-r['b256']] for r in tab])
        for i,v in enumerate(A):
            tab[i]['front_'+name]=int(not np.any(np.all(A<=v+1e-7,axis=1)&np.any(A<v-1e-7,axis=1)))
    table('tables/frontiers.csv',tab)
    # New deployment measurements compare only timed endpoints on the same device.
    rows=[]
    for r in readcsv('tables/capce.csv'):
        if r['kind']=='positive':rows.append(dict(name=r['name'],unit=r['unit'],tokens=float(r['tokens']),bytes=float(r['deploy']),writer=old[r['name'].split('-')[0]],work=float(r['ce_tokens']),latency=float(r['median']),p95=float(r['p95']),full=float(r['full']),b256=float(r['b256'])))
    for label,cols in [('cost',['tokens','bytes','writer','work','latency']),('timed',['bytes','writer','latency'])]:
        A=np.array([[r[k] for k in cols]+[-r['full'],-r['b256']] for r in rows])
        for i,v in enumerate(A):rows[i]['front_'+label]=int(not np.any(np.all(A<=v+1e-7,axis=1)&np.any(A<v-1e-7,axis=1)))
    table('tables/front_live.csv',rows)
if __name__=='__main__':
    analysis()
    if len(sys.argv)>1:ce()
