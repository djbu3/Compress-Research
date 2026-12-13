"""Bounded search with batched utility evaluation, independently checked against complete pools."""
from pool import *
from exact import table
from itertools import product
import collections

class Lookup:
    def __init__(self,c,rec,templ,ranking,cost,wt):
        self.c=c; self.wt=wt;self.cost=cost;self.n=len(cost)
        self.nq=ranking.shape[0];self.ids=np.arange(self.n)
        self.consolidation=(self.ids>=c.n).astype('i2')
        self.mask=1<<self.ids
        self.ranks=ranking.argsort(axis=1)
        self.rec=rec.astype('i2')@(1<<np.arange(c.n,dtype='i2'))
        self.ask=templ.astype('i2')@(1<<np.arange(c.n,dtype='i2'))
        self.pop=np.array([s.bit_count() for s in range(1<<c.n)],dtype='i2')
        self.rankbit=self.mask[ranking]
        self.rankcost=self.cost[ranking]
        self.rankrec=self.rec[ranking]
        self.i,self.j=np.triu_indices(self.n,1)
        self.codes=self.mask[self.i]|self.mask[self.j]
        self.paircost=self.cost[self.i]+self.cost[self.j]
        self.pairwork=self.consolidation[self.i]+self.consolidation[self.j]
        self.query=np.arange(self.nq)
    def score(self,states):
        admitted=((states[:,None,None]&self.rankbit[None,:,:])!=0)
        cum=np.cumsum(self.rankcost[None,:,:]*admitted,axis=-1,dtype='i2')
        emitted=admitted&(cum<=self.c.retrieval)
        records=np.bitwise_or.reduce(emitted*self.rankrec[None,:,:],axis=-1)
        count=self.pop[records&self.ask[None,:]]
        return self.c.alpha*(count==self.c.k)+(1-self.c.alpha)*(count/self.c.k)
    def bound(self,mode,pair,prior,sing,admitted,spec):
        idx=np.flatnonzero(pair);left=self.i[idx];right=self.j[idx]
        maxvalue=np.maximum(sing[left],sing[right])
        if mode=='cost':
            exception=self.paircost[idx,None]<=self.c.retrieval
        else:
            exception=spec[idx]
            if mode=='ranking':
                pre=np.cumsum(admitted*self.rankcost,axis=-1,dtype='i2')
                later=np.maximum(self.ranks[:,left],self.ranks[:,right]).T
                exception=exception&(pre[self.query[None,:],later]+self.paircost[idx,None]<=self.c.retrieval)
        return np.where(exception,1.,maxvalue)
    def choose(self,mode,check=False):
        t0=now();spec=None
        if mode in ('semantic','ranking'):
            a=self.rec[self.i,None];b=self.rec[self.j,None]
            spec=((a & ~b & self.ask)!=0)&((b & ~a & self.ask)!=0)&(self.paircost[:,None]<=self.c.retrieval)
        start=now();st=0;used=0;work=0;prior=0.;all_pairs=0;tried_pairs=0;tried_singles=0;seq=[];first_skip=0
        while True:
            eligible=((self.mask&st)==0)&(self.cost+used<=self.c.storage)&(self.consolidation+work<=self.c.work)
            if not eligible.any():break
            ids=np.flatnonzero(eligible)
            us=np.zeros((self.n,self.nq))
            us[ids]=self.score(st|self.mask[ids]);tried_singles+=len(ids)
            add=self.mask[ids];charges=self.cost[ids];actions=self.consolidation[ids];values=us[ids]@self.wt
            best=max(0.,np.max((values-prior)/charges))
            if mode!='one':
                feasible=((self.codes&st)==0)&(self.paircost+used<=self.c.storage)&(self.pairwork+work<=self.c.work)
                pairids=np.flatnonzero(feasible)
                all_pairs+=len(pairids)
                if mode!='all' and len(pairids):
                    bound=self.bound(mode,feasible,prior,us,(st&self.rankbit)!=0,spec)
                    if check:
                        reference=self.score(st|self.codes[pairids])
                        assert np.all(reference<=bound+1e-10)
                    ok=((bound@self.wt-prior)/self.paircost[pairids])>=best-1e-12
                    if st==0:first_skip=len(pairids)-int(ok.sum())
                    pairids=pairids[ok]
                if len(pairids):
                    scored=self.score(st|self.codes[pairids]);tried_pairs+=len(pairids)
                    add=np.r_[add,self.codes[pairids]]
                    charges=np.r_[charges,self.paircost[pairids]]
                    actions=np.r_[actions,self.pairwork[pairids]]
                    values=np.r_[values,scored@self.wt]
            gain=(values-prior)/charges;active=values>prior+1e-12
            if not active.any():break
            ix=np.flatnonzero(active&(gain>=gain[active].max()-1e-12))
            chosen=ix[np.lexsort((add[ix],actions[ix],charges[ix]))[0]]
            st|=int(add[chosen]);seq.append(st)
            used+=int(charges[chosen]);work+=int(actions[chosen]);prior=float(values[chosen])
        t1=now()
        return dict(method=mode,mask=st,sequence=seq,est=prior,singles=tried_singles,pairs=tried_pairs,
                    feasible=all_pairs,first_skip=first_skip,setup_ms=(start-t0)*1000,elapsed_ms=(t1-t0)*1000)

def scenario(seed,c):
    source=schema(seed,c);weight,_,_,future=demand(seed,c)
    t0=now();obj=Lookup(c,*source,weight['mix']);init=now()-t0
    methods=['all','one','cost','semantic','ranking']
    order=np.random.default_rng([701,seed]).permutation(methods)
    values={}
    for name in order:values[str(name)]=obj.choose(str(name))
    for mode in ['cost','semantic','ranking']:
        assert values[mode]['sequence']==values['all']['sequence']
        assert values[mode]['singles']==values['all']['singles']
        obj.choose(mode,check=True)
    assert values['ranking']['pairs']<=values['semantic']['pairs']<=values['cost']['pairs']<=values['all']['pairs']
    if c.retrieval==3:assert values['one']['sequence'][:1]==values['all']['sequence'][:1]
    # Independently enumerate the full pool for validation after sampling choice timings.
    w=objective_matrix(c,*source);matrix=c.alpha*w.hit+(1-c.alpha)*w.frac
    expected=matrix@weight['mix'];seen=matrix@future
    for method,k in [('all',2),('one',1)]:
        ix=greedy(w,expected,k)
        assert w.masks[ix]==values[method]['mask']
    optimum=exact(w,expected)
    rows=[]
    for name in methods:
        row=values[name]
        i=np.searchsorted(w.masks,row['mask'])
        assert abs(expected[i]-row['est'])<1e-10
        rows.append(dict(seed=seed,n=c.n,t=c.temporal,B=c.retrieval,init_ms=init*1000,**row,
                         future=seen[i],stored=w.full[i]@future,actual_all=w.hit[i]@future,
                         exact_est=expected[optimum],exact_future=seen[optimum]))
    return rows

def run(split):
    seeds=range(41001,41033) if split=='test' else [17,201];t0=now()
    out=[];folder=F/('gate_'+split);folder.mkdir(exist_ok=True)
    h=hashlib.sha256(Path('gate.py').read_bytes()+Path('pool.py').read_bytes()+Path('GATE-LOCK.md').read_bytes()).hexdigest()
    for seed in seeds:
        file=folder/f'{seed}.json'
        if file.exists():
            old=json.loads(file.read_text());assert old['hash']==h;rs=old['rows']
        else:
            rs=[]
            for n,t,b in product([8,10],[.25,.75],[3,4,6]):
                rs+=scenario(seed,Config(n=n,temporal=t,retrieval=b))
            tmp=file.with_suffix('.tmp');tmp.write_text(json.dumps(dict(hash=h,rows=rs)));tmp.replace(file)
        out+=rs; print(seed,len(rs),round(now()-t0,3),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    if not split=='test':return
    table('gate_decisions',out)
    def by(mode,cond=lambda r:True):
        return [x for x in out if x['method']==mode and cond(x)]
    stats=[]
    for b in (0,3,4,6):
        for t in (0.,.25,.75):
            cond=lambda r: (not b or r['B']==b) and (not t or r['t']==t)
            ref=by('all',cond)
            for m in ['all','one','cost','semantic','ranking']:
                g=by(m,cond)
                total=lambda data,k:sum(s[k] for s in data)
                mean=lambda k:total(g,k)/len(g)
                saving=1-total(g,'pairs')/total(ref,'pairs') if m!='one' else ''
                stats.append(dict(B=b,t=t,method=m,cases=len(g),utility=mean('future'),all=mean('actual_all'),exact=mean('exact_future'),
                                  single=mean('singles'),pairs=mean('pairs'),saved=saving,ms=mean('elapsed_ms'),startup=mean('setup_ms'),
                                  elapsed_saved=1-total(g,'elapsed_ms')/total(ref,'elapsed_ms')))
    table('gate_summary',stats)
    bs=np.random.default_rng(701).integers(len(seeds),size=(5000,len(seeds)))
    effects=[]
    for b in [3,4,6]:
        def means(t,k):return np.array([np.mean([s['future'] for s in by(k,lambda a:a['t']==t and a['B']==b and a['seed']==z)]) for z in seeds])
        a=means(.25,'all')-means(.25,'one')
        c=means(.75,'all')-means(.75,'one')
        for name,v in [('low',a),('high',c),('interaction',a-c)]:
            lo,hi=np.quantile(v[bs].mean(1),[.025,.975])
            effects.append(dict(B=b,contrast=name,delta=v.mean(),lo=lo,hi=hi))
    table('gate_effects',effects)
    print('counterfactuals',len(out),'wall',now()-t0,'hash',h)

if __name__=='__main__':run(sys.argv[1])
