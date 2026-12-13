"""Exact budget-aware Boolean reliability. No sampling over per-record coins."""
from lineage import *
from pgf import risks
def nested(diag,atoms,paths):
    def val(g):return diag.some(diag.every(diag.node(v,0,1) for v in gs) for gs in g)
    z={a:diag.apply(val(p),diag.apply(1,val(n),'xor'),'and') for a,(p,n) in atoms.items()}
    return diag.some(diag.every(z[a] for a in path) for path in paths)
def signed_mass(diag,left,right,prices,limits,p):
    # Propagate a signed mass from the two roots, merging identical residual Boolean states.
    n=min(sum(prices.values()),limits[-1])+1
    active=collections.defaultdict(lambda:np.zeros(n))
    if right:active[right][0]+=1
    if left:active[left][0]-=1
    keys=sorted(prices)
    for j,idx in enumerate(keys):
        if not active:break
        price=prices[idx]
        if len(active)==1 and 1 in active:
            vec=active[1]
            for key in keys[j:]:
                c=prices[key]
                tmp=p*vec[:-c];vec*=1-p;vec[c:]+=tmp
            break
        after=collections.defaultdict(lambda:np.zeros(n))
        for root,v in active.items():
            var,lo,hi=diag.nodes[root]
            assert var>=idx
            if var>idx:lo=hi=root
            if lo:after[lo]+=(1-p)*v
            if hi and price<n:after[hi][price:]+=p*v[:-price]
        active=after
    if not active:return np.zeros(len(limits))
    assert set(active)<={1}
    return np.cumsum(active[1])[np.minimum(n-1,limits)]
def delivery(it,part,order,cost,p):
    rank={i:k for k,i in enumerate(order)}
    changes=collections.defaultdict(list)
    for a,both in it[5].items():
        for label,gs in enumerate(both):
            for g in gs:
                t=max(rank[j] for j in g)
                changes[t].append((a,label,tuple(sorted({part[j] for j in g}))))
    seen={k:[[],[]] for k in it[5]};cs=collections.Counter();ns=collections.Counter()
    diag=Diagram();root=0;old=-1;res=np.zeros(len(CUTS))
    for t in sorted(changes):
        for j in order[old+1:t+1]:cs[part[j]]+=cost[j];ns[part[j]]+=1
        for a,l,g in changes[t]:seen[a][l].append(g)
        prev=root;root=nested(diag,seen,it[4]);old=t
        if prev==root:continue
        res[1:6]+=signed_mass(diag,prev,root,ns,K,p)
        res[6:]+=signed_mass(diag,prev,root,cs,B,p)
    res[0]=diag.prob(root,[p])[0]
    assert min(res)>=-1e-9 and max(res)<=1.000001
    return res
def run():
    allq=[]
    for h in TEST:
        path=Path('tables/boolean')/(h+'.csv')
        if not path.exists():
            data=[]
            for a in ['raw','event','atom']:
                s=endpoints(h,a);cases=[i for i in reviewed(s) if i[1]=='positive'];x=s['records']
                prices=[memory.tokens(t+'\n') for t in x]
                _,parent,day,*_=prepare(s)
                for model in ['mini','e5']:
                    z=np.load(D/'emb/test'/h/(model+'.npz'));rank=spans.order(z['Q']@z[('raw' if a=='raw' else a+'_all')+'__one'].astype('f').T)
                    for t in cases:
                        q=t[0];r=rank[q].tolist()
                        simple=len(t[4])==1 and all(len(pos)==1 and not neg for pos,neg in t[5].values())
                        parts=[parent,[day[j] for j in parent]]
                        # Group IDs can be integers only in the ordered decision diagram.
                        parts[1]=[day.index(d) for d in parts[1]]
                        for m,b in zip(['iid','session'],parts):
                            y=delivery(t,b,r,prices,.5)
                            assert abs(reliability(t,b,[.5])[0]-y[0])<1e-9
                            data.append(dict(h=h,arm=a,model=model,q=q,method=m,simple=int(simple),**{k:float(v) for k,v in zip(CUTS,y)}))
            table(path,data)
        allq+=readcsv(path);log(h,len(allq))
    out=[]
    for (a,m),records in group(allq,'arm model').items():
        for scope,g in [('all',records),('simple',[r for r in records if r['simple']=='1']),('other',[r for r in records if r['simple']=='0'])]:
            by=group(g,'h method')
            for cut in CUTS:
                u,v=[np.array([100*np.mean([float(s[cut]) for s in by[h,k]]) for h in TEST]) for k in ['iid','session']]
                out.append(dict(arm=a,model=m,scope=scope,cut=cut,cases=len(g)//2,independent=u.mean(),shared=v.mean(),**boot(v-u)))
    table('tables/boolean_summary.csv',out)
if __name__=='__main__':run()
