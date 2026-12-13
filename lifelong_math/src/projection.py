"""Offline response prediction under a known stream-size curve. No writes or retrieval."""
from lineage import *
from functools import lru_cache
def leading(diag,idx):
    # weight of the first nonzero reliability term at p=0
    z=[(10**6,0),(0,1)]
    for _,l,r in diag.nodes[2:]:
        i,m=z[l];j,n=z[r];k=min(i,j+1)
        z.append((k,(m if k==i else 0)+(n if k==j+1 else 0)))
    return z[idx]
def exact(item,part,pp):
    d=Diagram()
    def val(g):return d.some(d.every(d.node(part[t],0,1) for t in group) for group in g)
    atoms={a:d.apply(val(p),d.apply(1,val(n),'xor'),'and') for a,(p,n) in item[-1].items()}
    root=d.some(d.every(atoms[j] for j in path) for path in item[4])
    k,m=leading(d,root)
    return k,m,np.array(d.prob(root,pp))
def gather():
    rows=[];coeff=[];grid=np.linspace(0,1,21);allcases={}
    for h in DEV+TEST:
        for arm in ['raw','event','atom']:
            s=endpoints(h,arm);lines,parent,days,cost,head=prepare(s);items=[i for i in reviewed(s) if i[1]=='positive']
            for method in ['iid','session']:
                blocks0=blocks(lines,days,method)
                part=[blocks0[i] for i in parent]
                fn=storage(blocks0,days,cost,head);cap=[500,1000,1500,2000,3000,4000,5000,6000,8000,10000,12000,15000,18000,24000]
                pp=[solve_mu(fn,c) if c<s['tokens'] else 1 for c in cap]
                vals=[]
                for it in items:
                    k,m,y=exact(it,part,list(grid)+pp);vals.append(y)
                    coef=.1**k
                    coeff.append(dict(h=h,arm=arm,method=method,q=it[0],exponent=k if m else '',leading=m,r10=y[2],err=abs(m*coef-y[2]),single_err=abs(coef-y[2]),survivable=int(m>0),full=y[20]))
                mean=100*np.mean(vals,0)
                allcases[h,arm,method]=mean[:21]
                for j,c in enumerate(cap):
                    rows.append(dict(h=h,arm=arm,method=method,cap=c,source=s['tokens'],p=pp[j],exp_tokens=fn(pp[j])[0],full=mean[21+j]))
        log(h,len(rows))
    for r in rows:
        curve=np.mean([allcases[h,r['arm'],r['method']] for h in DEV],0)
        r.update(dev_curve=np.interp(r['p'],grid,curve),linear=curve[-1]*r['p'])
    table('tables/coefficients.csv',coeff);table('tables/curve.csv',rows)
    table('tables/dev_curve.csv',[dict(h=h,arm=a,method=m,p=p,full=value) for (h,a,m),v in allcases.items() for p,value in zip(grid,v)])
    agg=[]
    for (a,m,c),v in group([r for r in rows if r['h'] in TEST],'arm method cap').items():
        agg.append(dict(arm=a,method=m,cap=c,**{k:np.mean([r[k] for r in v]) for k in ['p','full','dev_curve','linear','exp_tokens']}))
    table('tables/break_even.csv',agg)
    table('tables/leading.csv',[dict(arm=a,method=m,n=len(g),multi=sum(v['leading']>1 for v in g),mae=100*np.mean([v['err'] for v in g]),single=100*np.mean([v['single_err'] for v in g])) for (a,m),g in group([r for r in coeff if r['h'] in TEST],'arm method').items()])
def compare():
    out=[]
    expected={(r['h'],r['arm'],r['method'],r['cap']):r for r in readcsv('tables/curve.csv')}
    records=readcsv('tables/thin/by_history.csv')
    for (h,a,c,m),g in group([r for r in records if r['kind']=='positive'],'h arm cap policy').items():
        target=expected[h,a,'iid' if m=='random' else 'session',c]
        actual=np.mean([float(r['full']) for r in g])
        out.append(dict(h=h,arm=a,cap=c,policy=m,actual=actual,b256=np.mean([float(r['b256']) for r in g]),deployed=np.mean([float(r['tokens']) for r in g]),**{k:float(target[k]) for k in ['full','dev_curve','linear']},**{'err_'+k:abs(actual-float(target[k])) for k in ['full','dev_curve','linear']}))
    table('tables/transfer_pred.csv',out)
    diag=[]
    for (a,m),g in group(out,'arm policy').items():
        for k in ['full','dev_curve','linear']:
            err=[np.mean([v['err_'+k] for v in g if v['h']==h]) for h in TEST]
            diag.append(dict(arm=a,mode=m,estimate=k,**boot(err)))
    table('tables/pred_errors.csv',diag)
if __name__=='__main__':(gather if sys.argv[1]=='curve' else compare)()
