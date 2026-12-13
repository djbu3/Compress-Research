"""Post-lock diagnostic of the strongest possible complete-message retrieval benefit."""
from analytic import *
from rank import B,K
def csv_rows(name):
    return list(csv.DictReader(open(f'runs/{name}.csv')))
def estimate():
    rng=np.random.default_rng(3721)
    exact=csv_rows('exact')
    ref={(int(i['case']),float(i['p'])):i for i in exact if i['pop']=='clock' and i['split']=='test'}
    d=csv_rows('test_case');index={(int(i['case']),float(i['p']),i['cut'],i['arm']):i for i in d}
    report=[]
    for p in P:
        for c in ['full']+['k'+str(k) for k in K]+['t'+str(k) for k in B]:
            for s in ['all','r=d','r>d']:
                rows=[]
                for (j,u),r in ref.items():
                    if u!=p or (s=='r=d' and int(r['multi'])) or (s=='r>d' and not int(r['multi'])):continue
                    a=index[j,p,c,'session'];b=index[j,p,c,'independent']
                    ok=c=='full' or (int(a['mlen']) if c.startswith('t') else int(a['r']))<=int(c[1:])
                    if not ok:
                        assert not float(a['marked']) and not float(b['marked'])
                    rows.append([ok,float(r['session'])*ok,float(r['independent'])*ok,float(a['marked']),float(b['marked'])])
                values=np.array(rows)
                vec=values[:,1]-values[:,2]
                vals,ct=np.unique(vec,return_counts=True)
                boot=rng.multinomial(len(vec),ct/len(vec),size=4000)@vals/len(vec)
                lo,hi=np.quantile(boot,[.025,.975])
                fit,l,r,sl,sr=values.mean(axis=0)
                report.append(dict(p=p,cut=c,stratum=s,n=len(vec),fits=fit,feasible_session=l,feasible_independent=r,
                    ceiling_difference=l-r,ceiling_lo=lo,ceiling_hi=hi,observed_session=sl,observed_independent=sr,observed_delta=sl-sr))
    save('envelope',report)
    # Assess expected precision vs the tradeoff in storage variance across all clock records.
    var=[]
    for item in csv_rows('eligibility'):
        if item['split']!='test':continue
        sh=load("runs/shape/"+item['case']+".json");cost=sh['cost'];n=len(cost);sz=sh['blocks']
        if not n:continue
        indiv=sum(k*k for k in cost)
        by_session=np.add.reduceat(np.array(cost,dtype='f8'),np.cumsum([0]+sz[:-1]))
        clust=by_session@by_session
        perm=indiv+(sum(cost)**2-indiv)*sum(k*(k-1) for k in sz)/max(1,n*(n-1))
        assert clust>=indiv and perm>=indiv
        var.append(dict(case=item['case'],tokens=sum(cost),n=n,indep_var=indiv/4,group_var=clust/4,perm_var=perm/4))
    save('var',var)
    print('var means',means(var,'tokens indep_var group_var perm_var'))
    replicas=csv_rows('test_replicas')
    rows=[]
    for (p,),v in group([r for r in replicas if float(r['p'])<1],'p'):
        u={(s['arm'],s['seed']):s for s in v}
        seeds=sorted(set(t['seed'] for t in v))
        for a,b in [('session','independent'),('pairs','shuffled')]:
            for f in ['stored','t256']:
                delta=[float(u[a,seed][f])-float(u[b,seed][f]) for seed in seeds]
                rows.append(dict(p=p,left=a,right=b,stat=f,n=len(delta),delta=np.mean(delta),se=np.std(delta,ddof=1)/len(delta)**.5,
                    low=min(delta),high=max(delta)))
    save('mc',rows)
if __name__=='__main__':estimate()
