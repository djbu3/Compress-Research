from summarize import *
def frac(n,d):return None if not d else n/d
def pair(rows):
    groups=collections.defaultdict(list)
    for row in rows:
        groups[row['track'],row['arm']].append(row)
    out=[]
    for ((t,a),g),((u,b),h) in itertools.permutations(groups.items(),2):
        if t!=u or a>=b:continue
        for k in ('retention','acquisition','conditional','unsupported'):
            ds=[(x[k]-y[k])*100 for x in g for y in h if x['conv']==y['conv'] and x[k]!=None and y[k]!=None]
            if not ds:continue
            s=np.random.default_rng(17).choice(ds,(2000,len(ds))).mean(1)
            out.append(dict(track=t,arm=a,reference=b,metric=k,n=len(ds),pp=np.mean(ds),lo95=np.percentile(s,2.5) if len(ds)>1 else '',hi95=np.percentile(s,97.5) if len(ds)>1 else ''))
    return out
def report(where):
    folder=Path('blind',where)
    f=list(csv.DictReader(open(folder/'fact_audit.csv')))
    claims=list(csv.DictReader(open(folder/'claim_audit.csv')))
    rows=[]
    for (c,t,a,s) in sorted(set((r['conv'],r['track'],r['arm'],r['session']) for r in f)):
        rs=[r for r in f if (r['conv'],r['track'],r['arm'],r['session'])==(c,t,a,s)]
        cs=[r for r in claims if (r['conv'],r['track'],r['arm'],r['session'])==(c,t,a,s)]
        d=dict(conv=c,track=t,arm=a,session=s,endpoint=rs[0]['endpoint'])
        for k,pop in [('retention',rs),('acquisition',[r for r in rs if r['new']=='1']),('conditional',[r for r in rs if r['prior_positive']=='1'])]+[(x,[r for r in rs if x in r['flags']]) for x in ['temporal','modality','negation','quantity','attribution']]:
            n=sum(int(r['retained']) for r in pop)
            d.update({k+'_n':len(pop),k+'_positive':n,k:frac(n,len(pop))})
        d.update({l:sum(r['label']==l for r in rs) for l in 'EAPCU'})
        d.update({'claim_'+l:sum(r['label']==l for r in cs) for l in 'SNUX'})
        d['unsupported']=frac(d['claim_N'],d['claim_N']+d['claim_S'])
        rows.append(d)
    write(folder/'per_conversation.csv',rows)
    last=[r for r in rows if r['endpoint'] in ('True','1')]
    write(folder/'paired.csv',pair(last))
    out=[]
    for t,a in sorted(set((r['track'],r['arm']) for r in last)):
        g=[r for r in last if (r['track'],r['arm'])==(t,a)]
        x=dict(track=t,arm=a,n=len(g))
        for k in g[0]:
            if k.startswith('claim_') or k.endswith(('_positive','_n')) or k in list('EAPCU'):x[k]=sum(r[k] for r in g)
        for k in ['retention','acquisition','conditional','unsupported','temporal','modality','negation','quantity','attribution']:
            vals=[r[k] for r in g if r[k]!=None]
            x[k]=np.mean(vals) if vals else None
        out.append(x)
        print(t,a,x['E'],x['retention_n'],x['acquisition_positive'],x['acquisition_n'],x['conditional_positive'],x['conditional_n'],x['claim_N'],x['claim_S'],x['claim_U'])
    write(folder/'summary.csv',out)
if __name__=='__main__':
    for name in sys.argv[1:]:report(name)
