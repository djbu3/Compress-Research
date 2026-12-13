"""Exact complete-evidence reliability under block Bernoulli thinning (evaluation only)."""
from envstudy import *
from functools import lru_cache
P=(.1,.25,.5,.75)
class Diagram:
    """Reduced ordered decision graph, with arbitrary reference Boolean combinations."""
    def __init__(self):
        self.nodes=[(10**10,0,0),(10**10,1,1)]
        self.memo={};self.cache={}
    def node(self,v,lo,hi):
        if lo==hi:return lo
        k=v,lo,hi
        if k not in self.memo:self.memo[k]=len(self.nodes);self.nodes.append(k)
        return self.memo[k]
    def apply(self,a,b,op):
        if b<a:return self.apply(b,a,op)
        if a<=1 and b<=1:return (a&b) if op=='and' else (a|b) if op=='or' else (a^b)
        if a==b:return 0 if op=='xor' else a
        if op=='and' and a<=1:return b if a else 0
        if op=='or' and a<=1:return 1 if a else b
        if (a,b,op) in self.cache:return self.cache[a,b,op]
        x,l,r=self.nodes[a];y,m,n=self.nodes[b];v=min(x,y)
        if x!=v:l=r=a
        if y!=v:m=n=b
        ans=self.node(v,self.apply(l,m,op),self.apply(r,n,op))
        self.cache[a,b,op]=ans
        return ans
    def every(self,seq):
        z=1
        for x in seq:z=self.apply(z,x,'and')
        return z
    def some(self,seq):
        z=0
        for x in seq:z=self.apply(z,x,'or')
        return z
    def prob(self,root,pp):
        c=[(0.,)*len(pp),(1.,)*len(pp)]
        for v,l,r in self.nodes[2:]:
            c.append(tuple(x+(y-x)*p for p,x,y in zip(pp,c[l],c[r])))
        return c[root]
def reliability(item,partition,pp,simple=False):
    i,kind,cat,k,paths,atoms=item
    d=Diagram()
    def val(g):
        return d.some(d.every(d.node(partition[t],0,1) for t in group) for group in g)
    atom={a:d.apply(val(p),d.apply(1,val(n),'xor'),'and') for a,(p,n) in atoms.items()}
    z=d.some(d.every(atom[a] for a in path) for path in paths)
    return d.prob(z,pp)
def prepare(s):
    lines=memory.unpack(s['memory']);parent=[];day=[];cost=[];head={}
    for j,l in enumerate(lines):
        day.append(memory.date(l));parent.extend([j]*len(memory.split(l)))
        cost.append(store.features(l)[2]);head[day[-1]]=memory.tokens('@'+day[-1]+'\n')
    assert len(parent)==len(s['records']) and sum(cost)+sum(head.values())==s['tokens']
    return lines,parent,day,cost,head
def blocks(lines,day,method,seed=0):
    if method=='iid':return list(range(len(lines)))
    k=0;out=[0]*len(lines)
    for _,g in itertools.groupby(range(len(day)),key=lambda i:day[i]):
        ids=list(g)
        if method=='session':
            for i in ids:out[i]=k
            k+=1
        elif method=='topic':
            us={i:store.features(lines[i])[0] for i in ids}
            while ids:
                i=ids.pop(0);out[i]=k
                if ids:
                    j=max(ids,key=lambda a:len(us[a]&us[i])/max(1,len(us[a]|us[i])))
                    ids.remove(j);out[j]=k
                k+=1
        else:
            if method=='shuffle':np.random.default_rng(seed+k).shuffle(ids)
            for j in range(0,len(ids),2):
                for i in ids[j:j+2]:out[i]=k
                k+=1
    return out
def storage(part,day,cost,head):
    info=collections.defaultdict(collections.Counter)
    for k,d,c in zip(part,day,cost):info[d][k]+=c
    def calc(p):
        mu=var=0.
        for d,v in info.items():
            H=head[d];none=(1-p)**len(v);body=sum(v.values())
            mu+=p*body+H*(1-none)
            var+=p*(1-p)*sum(y*y for y in v.values())+H*H*none*(1-none)+2*H*p*none*body
        return mu,math.sqrt(var)
    return calc
def solve_mu(fn,target):
    l=0.;r=1.
    for _ in range(40):
        m=(l+r)/2
        if fn(m)[0]<target:l=m
        else:r=m
    return (l+r)/2
def shortest(item,par):
    candidates=[]
    for path in item[4]:
        key=set()
        for a in path:
            pos,neg=item[5][a]
            if not pos:break
            key.update(min(pos,key=lambda v:(len(v),v)))
        else:candidates.append(key)
    if not candidates:return None
    g=min(candidates,key=lambda t:(len(t),sorted(t)))
    return len({par[i] for i in g})
def measure(h,arm):
    s=endpoints(h,arm);lines,parent,day,cost,head=prepare(s)
    info=[i for i in reviewed(s) if i[1]=='positive'];n=len(info)
    results=[];individual=[];bycond=[];basecost=storage(list(range(len(lines))),day,cost,head)
    for method in ['iid','pair','session','topic','shuffle']:
        trials=8 if method=='shuffle' else 1
        vec=[];pay=[]
        for rep in range(trials):
            part=blocks(lines,day,method,seed=1729+rep*997)
            calc=storage(part,day,cost,head)
            adjusted=[solve_mu(calc,basecost(p)[0]) for p in P]
            gr=[part[i] for i in parent]
            ys=[reliability(t,gr,[*P,*adjusted,1.0]) for t in info]
            if method=='iid':ref=np.asarray(ys);q0=np.array([shortest(t,gr) or math.inf for t in info])
            else:assert (np.array(ys)[:,-1]==ref[:,-1]).all()
            vec.append(ys)
            pay.append([[*calc(p),u,*calc(u)] for p,u in zip(P,adjusted)])
        z=np.mean(vec,0);bill=np.mean(pay,0)
        for j,p in enumerate(P):
            mu,sd,u,mu2,sd2=bill[j]
            results.append(dict(h=h,arm=arm,method=method,p=p,n=n,tokens=mu,sd_tokens=sd,full=100*z[:,j].mean(),base=100*ref[:,j].mean(),delta=100*(z[:,j]-ref[:,j]).mean(),gain=100*np.maximum(0,z[:,j]-ref[:,j]).mean(),harm=100*np.maximum(0,ref[:,j]-z[:,j]).mean(),match_p=u,match_tokens=mu2,match_full=100*z[:,4+j].mean(),match_delta=100*(z[:,4+j]-ref[:,j]).mean()))
        if method in ('session','pair','topic'):
            for l,t in enumerate(info):
                ii,kind,cat,k,paths,atoms=t
                multi=len(paths)>1 or any(len(p)>1 for p,n in atoms.values())
                conflict=any(n for p,n in atoms.values())
                size=shortest(t,gr)
                predicted=0 if size is None else .5**size-.5**q0[l]
                individual.append(dict(h=h,arm=arm,method=method,q=ii,cat=cat,first=k,k_atoms=min(map(len,paths)),full=ref[l,-1],multi=int(multi),conflict=int(conflict),simple_delta=predicted,**{f'd{round(p*100)}':z[l,j]-ref[l,j] for j,p in enumerate(P)},p50_base=ref[l,2],p50=z[l,2]))
    return results,individual
def run(cohort):
    root=Path('tables',cohort)
    results=[];decisions=[]
    for h in ids(cohort):
        for a in ['raw','event','atom']:
            g,v=measure(h,a);results+=g;decisions+=v;log(h,a,len(v))
    table(root/'reliability.csv',results);table(root/'paths.csv',decisions)
    out=[]
    for (a,m,p),g in group(results,'arm method p').items():
        out.append(dict(arm=a,method=m,p=p,**{i:np.mean([t[i] for t in g]) for i in 'tokens sd_tokens full base gain harm match_p match_tokens match_full match_delta'.split()},**boot([r['delta'] for r in g])))
    table(root/'survival.csv',out)
    diag=[]
    for (a,m),g in group(decisions,'arm method').items():
        diag.append(dict(arm=a,method=m,n=len(g),rise=sum(r['d50']>1e-9 for r in g),fall=sum(r['d50']<-1e-9 for r in g),switch=sum(r['d10']*r['d75']<-1e-10 for r in g),fall_multi=sum(r['d50']<-1e-9 and r['multi'] for r in g),pred=np.mean([r['simple_delta'] for r in g])*100,net=np.mean([r['d50'] for r in g])*100,mae=np.mean([abs(r['simple_delta']-r['d50']) for r in g])*100))
    table(root/'survival_diagnostic.csv',diag)
if __name__=='__main__':run(sys.argv[1])
