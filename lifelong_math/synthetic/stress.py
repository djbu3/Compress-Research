"""Stress a bounded greedy search against sparse scans, with actual variable item costs."""
from gate import *

class Sparse(Lookup):
    def __init__(self,c,rec,templ,ranking,cost,wt):
        self.c=c; self.wt=wt;self.cost=cost;self.n=len(cost)
        self.nq=len(templ);self.ids=np.arange(self.n)
        self.consolidation=(self.ids>=c.n).astype('i2')
        self.mask=1<<self.ids;assert self.n<63
        self.ranks=ranking.argsort(axis=1)
        self.rec=rec.astype('i8')@(1<<np.arange(c.n,dtype='i8'))
        self.ask=templ.astype('i8')@(1<<np.arange(c.n,dtype='i8'))
        self.rankbit=self.mask[ranking]
        self.rankcost=self.cost[ranking]
        self.i,self.j=np.triu_indices(self.n,1)
        self.codes=self.mask[self.i]|self.mask[self.j]
        self.paircost=self.cost[self.i]+self.cost[self.j]
        self.pairwork=self.consolidation[self.i]+self.consolidation[self.j]
        self.query=np.arange(self.nq)
    def score(self,states):
        # A batch holds only moves from the same current set with equal action cardinalities.
        active=np.nonzero((states[:,None]&self.mask)!=0)[1].reshape(len(states),-1)
        order=self.ranks[:,active].argsort(axis=2,kind='stable')
        sort_ids=active[np.arange(len(states))[None,:,None],order]
        spent=np.cumsum(self.cost[sort_ids],axis=-1,dtype='i2')
        b=np.bitwise_or.reduce(self.rec[sort_ids]*(spent<=self.c.retrieval),axis=-1).T
        count=np.bitwise_count(b&self.ask[None,:])
        return self.c.alpha*(count==self.c.k)+(1-self.c.alpha)*(count/self.c.k)

def study(seed,n,hetero,clone,rep):
    r=np.random.default_rng([seed,n,17])
    c=Config(n=n,temporal=.25)
    rec,template,ranking,cost=schema(seed,c)
    if clone:
        pos=ranking.argsort(axis=1)
        for j in range(n+1,len(rec),2):
            rec[j]=rec[j-1]
            pos[:,j]=pos[:,j-1]
        ranking=pos.argsort(axis=1,kind='stable')
    if hetero:
        cost[:n]=r.integers(1,4,size=n)
        cost[n:]=r.integers(2,6,size=len(rec)-n)
        cost[n]=5
    known,_,_,truth=demand(seed,c)
    args=(c,rec,template,ranking,cost,known['mix'])
    t0=now();s=Sparse(*args);duration=1000*(now()-t0)
    order=['all','cost','semantic','ranking','one']
    output=[];verify={}
    for k in range(rep):
        for name in r.permutation(order):
            row=s.choose(str(name));verify[name]=row
            u=float(s.score(np.array([row['mask']]))[0]@truth)
            output.append(dict(seed=seed,n=n,hetero=hetero,dup=clone,rep=k,setup_common_ms=duration,future=u,**row))
        for name in order[1:-1]:
            assert verify[name]['sequence']==verify['all']['sequence']
    checked=0
    for name in order[1:-1]:
        t=s.choose(name,check=True);assert t['sequence']==verify['all']['sequence']
        checked+=t['feasible']*s.nq
    if n==12:
        d=Lookup(*args)
        for name in order:assert d.choose(name)['sequence']==verify[name]['sequence']
    return output,checked
def run(split):
    start=now();seedlist=[17,201] if split=='pilot' else range(42001,42017)
    root=F/('stress_'+split);root.mkdir(exist_ok=True)
    digest=hashlib.sha256(b''.join(Path(p).read_bytes() for p in ('gate.py','pool.py','stress.py','STRESS-LOCK.md'))).hexdigest()
    out=[];total=0
    for seed in seedlist:
        file=root/f'{seed}.json'
        if file.exists():
            d=json.loads(file.read_text());assert d['version']==digest;out+=d['rows'];total+=d['checks'];continue
        cases=[];checks=0
        for n,hetero,clone in product((12,24,40),(0,1),(0,1)):
            rows,verify=study(seed,n,hetero,clone,1 if split=='pilot' else 3)
            cases+=rows;checks+=verify
        tmp=file.with_suffix('.tmp');tmp.write_text(json.dumps(dict(version=digest,rows=cases,checks=checks)));tmp.replace(file)
        out+=cases;total+=checks
        print('seed',seed,'cumulative',now()-start,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    print('bound-checks',total,'version',digest)
    if split!='test':return
    table('stress_decisions',out)
    ix=np.random.default_rng(701).integers(0,len(seedlist),size=(5000,len(seedlist)))
    summary=[]
    for group,values in [('all',[None]),('n',[12,24,40]),('hetero',[0,1]),('dup',[0,1])]:
        for v in values:
            rows=out if v is None else [r for r in out if r[group]==v]
            def gather(method,key):
                return np.array([np.mean([r[key] for r in rows if r['seed']==seed and r['method']==method]) for seed in seedlist])
            ref=gather('all','elapsed_ms')
            pairs=gather('all','pairs')
            for method in ['all','one','cost','semantic','ranking']:
                t=gather(method,'elapsed_ms')
                lo,hi=np.quantile(1-t[ix].mean(1)/ref[ix].mean(1),[.025,.975])
                count=gather(method,'pairs')
                summary.append(dict(group=group,condition=v,method=method,ms=t.mean(),wall_saved=1-t.mean()/ref.mean(),lo=lo,hi=hi,
                                   pairs=count.mean(),pair_saved=1-count.mean()/pairs.mean() if method!='one' else '',
                                   future=gather(method,'future').mean()))
    table('stress_summary',summary)
if __name__=='__main__':run(sys.argv[1])
