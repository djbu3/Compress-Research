"""Static discrete memory model. Public lookups and history are separate from future demand."""
from dataclasses import asdict,dataclass,replace
import json,hashlib,sys,resource
from pathlib import Path
from time import perf_counter as now
import numpy as np

@dataclass(frozen=True)
class Config:
    n:int=8
    redundancy:float=.5
    overlap:float=.45
    k:int=2
    alpha:float=.85
    temporal:float=.75
    drift:float=.25
    storage:int=9
    retrieval:int=4
    work:int=2
PARAMETERS=dict(n=[6,10],redundancy=[0.,1.],overlap=[0.,.9],k=[1,3],alpha=[0.,1.],temporal=[.25,1.],
                drift=[0.,1.],storage=[6,12],retrieval=[3,6],work=[0,4])
NTRAIN=256
F=Path('results')
def settings():
    yield 'base',Config()
    for field,vals in PARAMETERS.items():
        for v in vals:yield field+'_'+str(v),replace(Config(),**{field:v})

def normalize(x):
    return x/np.maximum(1e-12,np.linalg.norm(x,axis=1,keepdims=True))

def demand(seed,c):
    """Synthetic frequency learning. Only four deterministic weights, design matrix and old counts leave training inputs."""
    r=np.random.default_rng([seed,1]);n=c.n
    salience=np.repeat(r.normal(size=n),2)
    historical=r.normal(size=2*n)
    fresh=r.normal(size=2*n)
    is_local=np.tile([1,0],n).astype(float)
    def prior(shock):
        score=np.exp(.8*salience+shock)
        return score*is_local/(score@is_local)*c.temporal+score*(1-is_local)/(score@(1-is_local))*(1-c.temporal)
    public=prior(0.)
    past=prior(historical)
    y=(1-c.drift)*past+c.drift*prior(fresh)
    count=r.multinomial(24,past)
    h=count/24.
    u=np.full(2*n,1/(2*n))
    X=np.stack((np.ones_like(salience),is_local,salience,public,h,np.log1p(count),np.sqrt(public),np.log1p(count)*public),axis=1)
    observable={'uniform':u,'public':public,'history':h,'mix':.5*h+.5*public}
    return observable,X,count,y

def fit():
    # Ridge fit from other synthetic histories. Unpenalized intercept.
    xs=[];ys=[]
    for seed in range(10000,10000+NTRAIN):
        _,x,_,y=demand(seed,Config());xs.append(x);ys.append(y)
    x=np.vstack(xs);y=np.hstack(ys)
    return np.linalg.solve(x.T@x+.1*np.diag([0]+[1]*(x.shape[1]-1)),x.T@y)
def predict(x,coef):
    v=np.maximum(x@coef,0)
    return v/v.sum() if v.sum()>0 else np.full(len(v),1/len(v))

def schema(seed,c):
    """Every eligible query template and candidate follows known public syntax."""
    n=c.n; pairs=n//2
    assert n%2==0 and n>=6
    # Anchor, time neighbor, then same-time next subject. Cross-subject templates skip the time neighbor.
    templates=[]
    for i in range(n):
        next_same=(i+2)%n; next_other=(i+4)%n
        templates.extend([[i,i^1,next_same][:c.k],[i,next_same,next_other][:c.k]])
    template=np.zeros((2*n,n),bool)
    for j,t in enumerate(templates):template[j,t]=True
    records=np.zeros((n+pairs,n),bool);records[:n]=np.eye(n,dtype=bool)
    r=np.random.default_rng([seed,2]);extra=set(r.permutation(pairs)[:round(pairs*c.redundancy)].tolist())
    for i in range(pairs):
        records[n+i,[2*i,2*i+1]]=True
        if i in extra:records[n+i,(2*i+2)%n]=True
    # Each identity has a unique attribute and shares a subject vector. Controlled key crowding.
    r=np.random.default_rng([seed,3]);p=32
    a=normalize(r.normal(size=(n,p)));topic=normalize(r.normal(size=(pairs,p)))
    code=normalize(np.sqrt(1-c.overlap)*a+np.sqrt(c.overlap)*np.repeat(topic,2,axis=0))
    record_key=normalize(records@code)
    # Lookup is an immutable synthetic key per template. Hidden intent (all vs single) is never supplied.
    cue=normalize(template@code+.55*code[np.repeat(np.arange(n),2)])
    key=normalize(cue+.8*normalize(r.normal(size=cue.shape)))
    scores=key@record_key.T
    ranking=np.argsort(-scores,axis=1,kind='stable')
    charge=np.array([2]*n+[3]*pairs,dtype=np.int16)
    return records,template,ranking,charge

def feasible(c,cost):
    n=c.n;m=len(cost)
    powers=1<<np.arange(m)
    ids=np.arange(1<<m)
    allbits=(ids[:,None]&powers)>0
    total=allbits.astype('i2')@cost
    work=allbits[:,n:].sum(1)
    valid=(total<=c.storage)&(work<=c.work)
    return ids[valid],allbits[valid],total[valid],work[valid]

@dataclass
class Matrix:
    masks:np.ndarray
    bits:np.ndarray
    charge:np.ndarray
    work:np.ndarray
    full:np.ndarray
    full_frac:np.ndarray
    hit:np.ndarray
    frac:np.ndarray
    returned:np.ndarray

def objective_matrix(c,records,template,ranking,cost):
    masks,bits,charge,work=feasible(c,cost)
    # Complete route is one conjunctive template here. Alternative representations are ORs per fact.
    covers=(bits.astype('i2')@records.astype('i2'))>0
    full_count=covers.astype('i2')@template.astype('i2').T
    full=full_count==c.k
    q=len(ranking);hit=np.empty_like(full)
    count=np.empty_like(full_count)
    returned=np.empty_like(full_count)
    # Use bitwise OR, so repeated facts count once.
    recbits=records.astype('i2')@(1<<np.arange(c.n,dtype='i2'))
    askbits=template.astype('i2')@(1<<np.arange(c.n,dtype='i2'))
    popcount=np.array([i.bit_count() for i in range(1<<c.n)],dtype='i2')
    for j,rank in enumerate(ranking):
        length=np.zeros(len(bits),dtype='i2');u=np.zeros(len(bits),dtype='i2');spent=u.copy()
        for t in rank:
            enabled=bits[:,t]
            length+=enabled*cost[t]
            included=enabled&(length<=c.retrieval)
            spent+=included*cost[t]
            u|=included*recbits[t]
        count[:,j]=popcount[u&askbits[j]]
        returned[:,j]=spent
    hit=count==c.k
    assert np.all(count<=full_count)
    return Matrix(masks,bits,charge,work,full,full_count/c.k,hit,count/c.k,returned)

def exact(w,values,eligible=None):
    if eligible is None:eligible=np.ones(len(values),bool)
    ids=np.flatnonzero(eligible&(values>=values[eligible].max()-1e-12))
    return ids[np.lexsort((w.masks[ids],w.work[ids],w.charge[ids]))[0]]

def greedy(w,values,steps=1,atom_only=False):
    pos=0;L=w.bits.sum(1)
    while True:
        ok=((w.masks&w.masks[pos])==w.masks[pos])&(L>L[pos])&(L<=L[pos]+steps)
        if atom_only:ok&=w.work==0
        ok&=values>values[pos]+1e-12
        if not ok.any():return pos
        v=(values-values[pos])/np.maximum(1,w.charge-w.charge[pos])
        pos=exact(w,v,ok)

def choose(w,alpha,d):
    """Returns choices using only supplied predictors."""
    f=alpha*w.hit+(1-alpha)*w.frac
    g=alpha*w.full+(1-alpha)*w.full_frac
    v=f@d['mix']
    methods={'atoms_greedy':lambda:greedy(w,w.full_frac@d['mix'],atom_only=True),
             'coverage':lambda:greedy(w,w.full_frac@d['mix']),
             'greedy_one':lambda:greedy(w,v),'greedy_two':lambda:greedy(w,v,steps=2),
             'exact_store':lambda:exact(w,g@d['mix']),
             'exact_fraction':lambda:exact(w,w.frac@d['mix']),
             'exact_atoms':lambda:exact(w,v,w.work==0)}
    selected={};elapsed={}
    for name,fun in methods.items():
        start=now();selected[name]=int(fun());elapsed[name]=1e3*(now()-start)
    for method,h in d.items():
        start=now();selected[method]=int(exact(w,f@h));elapsed[method]=1e3*(now()-start)
    return selected,elapsed

def experiment(seed,label,c,coef):
    t0=now();records,template,ranking,cost=schema(seed,c)
    known,x,counts,y=demand(seed,c)
    t1=now();known['ridge']=predict(x,coef);t2=now()
    w=objective_matrix(c,records,template,ranking,cost);t3=now()
    selected,timing=choose(w,c.alpha,known);t4=now()
    # Only from here on use the synthetic test law, for diagnostic bounds and scoring only.
    f=c.alpha*w.hit+(1-c.alpha)*w.frac
    g=c.alpha*w.full+(1-c.alpha)*w.full_frac
    actual=f@y
    start=now();selected['oracle']=int(exact(w,actual));timing['oracle']=1e3*(now()-start)
    best=actual[selected['oracle']]
    results=[]
    for m,i in selected.items():
        results.append(dict(method=m,mask=int(w.masks[i]),storage=int(w.charge[i]),work=int(w.work[i]),return_cost=float(w.returned[i]@y),
                            full=float(w.full[i]@y),partial_full=float(w.full_frac[i]@y),stored=float(g[i]@y),
                            all_retrieved=float(w.hit[i]@y),partial=float(w.frac[i]@y),utility=float(actual[i]),
                            regret=float(best-actual[i]),select_ms=timing[m]))
    assert all(row['regret']>=-1e-10 for row in results)
    if c.alpha==0:assert selected['mix']==selected['exact_fraction']
    if c.work==0:assert selected['mix']==selected['exact_atoms']
    return dict(seed=seed,setting=label,params=asdict(c),counts=counts.tolist(),future=y.tolist(),
                features=x.tolist(),estimate={method:weights.tolist() for method,weights in known.items()},
                n_options=len(w.masks),valid=len(w.masks),schema_ms=1e3*(t1-t0),ridge_ms=1e3*(t2-t1),
                pool_ms=1e3*(t3-t2),selection_ms=1e3*(t4-t3),wall_ms=1e3*(now()-t0),measurements=results)

def main(split):
    seeds={'debug':[17],'pilot':range(201,209),'holdout':range(31001,31065)}[split]
    base=F/split;base.mkdir(exist_ok=True,parents=True)
    codehash=hashlib.sha256(Path(__file__).read_bytes()+Path('LOCK.md').read_bytes()).hexdigest()
    t0=now();coef=fit();train=now()-t0
    print('version',sys.version,'numpy',np.__version__,'hash',codehash,'train_s',train,'coef',coef.tolist(),flush=True)
    for seed in seeds:
        dst=base/f'{seed}.json'
        if dst.exists():
            old=json.loads(dst.read_text())
            assert old['version']==codehash and len(old['rows'])==21
            print('reuse',seed);continue
        rows=[experiment(seed,label,c,coef) for label,c in settings()]
        record=dict(version=codehash,seed=seed,train_s=train,coef=coef.tolist(),rows=rows)
        tmp=dst.with_suffix('.tmp')
        tmp.write_text(json.dumps(record,separators=(',',':'),allow_nan=False));tmp.replace(dst)
        print('seed',seed,'cases',len(rows),'wall_s',round(now()-t0,3),'maxrss_kib',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
if __name__=='__main__':main(sys.argv[1])
