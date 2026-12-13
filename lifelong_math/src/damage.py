from capce import *
def run():
    counts=[];spot=[];details=[];timed=[]
    for h in TEST:
        edges={}
        for a in ['raw','event','atom']:
            v=endpoints(h,a)['records']
            edges[a]={(v[i],v[j]) for i,j in spans.edges(v)}
        with gzip.open('ce/score/'+h+'.json.gz','rt') as f:live=json.load(f)['live']
        for name,s,meta in endpoints_ce(h):
            x=s['records'];A=name.split('-')[0];adj=spans.edges(x)
            joined=np.mean([(x[i],x[j]) not in edges[A] for i,j in adj]) if A in edges and adj else None
            rows,more=[],[]
            for k in ('one','pair'):
                table0={r[0]:r for r in gzrows(Path('audit/ce',h,name+'-'+k+'.gz'))}
                rows.append(table0)
                times=live[name+'_'+k]
                for rec in times:
                    q=rec['q'];r=table0.get(q)
                    if r is None:continue
                    out=rec['first']
                    assert sha(''.join(x[i]+'\n' for i in out))==rec['hash']
                    same=r[-1][:r[6][6]]==out
                    timed.append(dict(h=h,name=name,q=q,kind=r[1],k=k,identical=int(same),calls=rec['pairs'],tokens=rec['charge'],ms=rec['ms']))
                    if same:continue
                    case=next(i for i in reviewed(s) if i[0]==q)
                    verdict=judge.answers([case],{q:np.array(out,dtype='i')},np.array([memory.tokens(t+'\n') for t in x]))[0]
                    spot.append(dict(h=h,name=name,unit=k,q=q,kind=r[1],batch=r[4][7],live=verdict[4][7],order=str(out),previous=str(r[-1][:r[6][6]])))
            for q,r in rows[0].items():
                if r[1]!='positive':continue
                u=rows[1][q];assert u[4][0]==r[4][0]
                status=r[4][0];y=status=='E';i=r[4][7]=='E';j=u[4][7]=='E'
                v=dict(h=h,name=name,q=q,status=status,one=int(i),pair=int(j),rescue=int(j and not i and y),harm=int(i and not j and y),
                 available=int(y and not i),exposed=int(y and i),exception=int(not y)*(int(j)-int(i)),partial=int(0<u[5][7]<1),deliver_conflict=int(u[4][7]=='C'))
                details.append(v);more.append(v)
            text=['one','pair','rescue','harm','available','exposed','exception','partial','deliver_conflict']
            counts.append(dict(h=h,name=name,n=len(more),new_edges=joined,**{z:pct([r[z] for r in more]) for z in text}))
        log(h,len(details))
    table('tables/ce_queries.csv',details);table('tables/ce_switch.csv',spot);table('tables/ce_samples.csv',timed);table('tables/ce_account_hist.csv',counts)
    agg=[]
    for (name,),g in group(counts,'name').items():
        y={k:np.mean([r[k] for r in g]) for k in text}
        assert abs(y['pair']-y['one']-y['rescue']+y['harm']-y['exception'])<1e-8
        agg.append(dict(name=name,new_edges=pct([r['new_edges'] for r in g if r['new_edges'] is not None]) if '-' in name else '',**y,
                        recovered_pct=100*y['rescue']/max(1e-8,y['available']),hurt_pct=100*y['harm']/max(1e-8,y['exposed'])))
    table('tables/ce_account.csv',agg)
    print('scored',len(timed),'mismatch',len(spot),'judgment changes',sum(q['batch']!=q['live'] for q in spot))
if __name__=='__main__':run()
