"""Query supervision from training paths. Evaluation engines see text and stored records only."""
import csv, itertools, json, os, re, signal, sys
from pathlib import Path
from time import perf_counter
import numpy as np
import bench, rank, controls
ROOT=Path('neural')
ROLES=('', 'mentor','partner')
TERMS=('club', 'brings', 'transport','pet','hobby','avoids','base','visits','denied','possible')
PREFIXES=[(i,j) for i in range(3) for j in range(3) if i or not j]
PROGRAMS=[p+(k,) for p in PREFIXES for k in range(len(TERMS))]
HIDDEN={'hidden','deep'}
PHRASE={'phrase','deep'}
DECODE={'backward','local','nodate','nopolarity','marginal'}
GATE={'bm25','grammar','schema'}
def predictions():
    with (ROOT/'predictions.tsv').open() as f:return list(csv.DictReader(f,delimiter='\t'))
ALL=sorted(set(x[k] for x in predictions() for k in ('method','baseline'))|GATE)
def label(path):
    r=[ROLES.index(x[1]) for x in path if x[1] in ROLES]
    last=path[-1]
    return tuple((r+[0,0])[:2])+(TERMS.index(last[1] if last[4]=='confirmed' else last[4]),)
def features(q,people,model):
    terms=rank.words(q)
    ts=['#person' if t in people and model!='names' else '#number' if t.isdigit() and model!='digits' else t for t in terms]
    if model in PHRASE:return ts+[a+' '+b for a,b in zip(ts,ts[1:])]
    if model=='side':
        b=ts.index('#person') if '#person' in ts else -1
        return [('before/' if j<b else 'after/')+t for j,t in enumerate(ts)]
    return ts
def matrix(rows,voc,binary):
    X=np.zeros((len(rows),len(voc)))
    for j,t in enumerate(rows):
        for w in t:
            if w in voc:X[j,voc[w]]+=1
    if binary:X=np.minimum(X,1)
    return rank.norm(X)
def examples(kind,tiny):
    X=[];Y=[]
    blocks=bench.block('train') if tiny else bench.block('train')+bench.block('train',1)
    for seed,h in blocks:
        for variant in ('plain','plain' if kind=='plain' else 'paraphrase'):
            s,g=bench.inputs(seed,h,variant)
            names={f[0].lower() for a in s for f in a}
            for q,c,paths,answer in g:
                X.append(features(q,names,kind))
                y=label(paths[0])
                assert all(label(p)==y for p in paths)
                if kind=='sorted':y=tuple(sorted(y[:2],key=lambda i:i or 4))+(y[-1],)
                Y.append(y)
    voc={k:i for i,k in enumerate(sorted(set(itertools.chain.from_iterable(X))))}
    Y=np.array(Y)
    if kind=='joint':Y=np.array([[PROGRAMS.index(tuple(y))] for y in Y])
    return matrix(X,voc,kind=='binary'),Y,voc,blocks
def initialize(kind,d,outputs,seed):
    r=np.random.default_rng(seed)
    widths=[d,32,outputs] if kind in HIDDEN else [d,outputs]
    params=[]
    for m,n in zip(widths,widths[1:]):
        params.extend([r.normal(0,(2/(m+n))**.5,(m,n)), np.zeros(n)])
    return params
def forward(X,pars,sizes):
    A=np.tanh(X@pars[0]+pars[1]) if len(pars)==4 else X
    Z=A@pars[-2]+pars[-1]
    probs=[];i=0
    for w in sizes:
        t=Z[:,i:i+w];z=np.exp(t-t.max(axis=1,keepdims=True))
        probs.append(z/z.sum(axis=1,keepdims=True));i+=w
    return A,probs
def gradient(X,Y,w,pars,sizes):
    A,probs=forward(X,pars,sizes)
    n=len(X);rows=np.arange(n);loss=np.zeros(n)
    for j,p in enumerate(probs):
        loss-=np.log(p[rows,Y[:,j]].clip(1e-300))
        p[rows,Y[:,j]]-=1
    dz=np.hstack(probs)*w[:,None]/n
    grad=[A.T@dz,dz.sum(axis=0)]
    if len(pars)==4:
        dt=(dz@pars[2].T)*(1.-A**2)
        grad=[X.T@dt,dt.sum(axis=0)]+grad
    return loss,grad
def finite():
    checks=0
    for k in ('linear','joint','hidden','deep'):
        sizes=[70] if k=='joint' else [3,3,10]
        for seed in (810,411):
            r=np.random.default_rng(seed)
            x=r.normal(size=(80,16));y=np.array([r.integers(0,n,80) for n in sizes]).T
            w=.1+r.random(80);p=initialize(k,16,sum(sizes),seed)
            _,gr=gradient(x,y,w,p,sizes)
            for a,g in zip(p,gr):
                assert np.isfinite(g).all() and (np.abs(g)>0).all()
                u=r.normal(size=a.shape);u/=np.linalg.norm(u)
                a+=1e-5*u
                hi=np.mean(w*gradient(x,y,w,p,sizes)[0])
                a-=2e-5*u
                lo=np.mean(w*gradient(x,y,w,p,sizes)[0])
                assert abs((hi-lo)/2e-5-(u*g).sum())<1e-7
                a+=1e-5*u
                checks+=1
    print('gradient directional checks',checks)
def fit(kind,seed,lr,tiny=False):
    X,Y,voc,blocks=examples(kind,tiny)
    if kind=='shuffle':Y=np.random.default_rng(777).permutation(Y)
    sizes=[70] if kind=='joint' else [3,3,10]
    if kind=='nn':return dict(params=[X,Y],sizes=sizes,voc=voc,blocks=blocks,n=len(X))
    pars=initialize(kind,X.shape[1],sum(sizes),seed)
    w=np.ones(len(X))
    if kind=='rare':
        _,ids,cnt=np.unique(Y,axis=0,return_inverse=True,return_counts=True)
        w=cnt[ids]**-.5;w/=w.mean()
    a=[np.zeros_like(t) for t in pars];b=[np.zeros_like(t) for t in pars]
    seen=[np.zeros_like(t,dtype=bool) for t in pars]
    batches=np.random.default_rng(137).integers(0,len(X),size=(4 if tiny else 48,96))
    init=gradient(X,Y,w,pars,sizes)[0].mean()
    for step,ix in enumerate(batches,1):
        if kind=='hard' and step==len(batches)//2+1:
            w=.05+gradient(X,Y,w,pars,sizes)[0];w/=w.mean()
        _,g=gradient(X[ix],Y[ix],w[ix],pars,sizes)
        for j,(p,d) in enumerate(zip(pars,g)):
            seen[j]|=(d!=0)
            a[j]=.9*a[j]+.1*d;b[j]=.999*b[j]+.001*d*d
            p-=lr*(a[j]/(1-.9**step))/(np.sqrt(b[j]/(1-.999**step))+1e-8)
    final=gradient(X,Y,w,pars,sizes)[0].mean()
    assert np.isfinite(final)
    return dict(params=pars,sizes=sizes,voc=voc,blocks=blocks,n=len(X),loss_before=float(init),loss_after=float(final),
                unused=sum(int((~z).sum()) for z in seen))
def predict(kind,M,text,people):
    X=matrix([features(text,people,kind)],M['voc'],kind=='binary')
    if kind=='nn':
        A,Y=M['params']
        return tuple(Y[(A@X[0]).argmax()]),None
    _,ps=forward(X,M['params'],M['sizes'])
    if kind=='joint':return PROGRAMS[int(np.argmax(ps[0]))],None
    return tuple(int(z.argmax()) for z in ps),ps

def prepare(I):
    I.people={name.lower():name for name in I.by}
    I.walk={};I.back={};I.terminal={}
    for i,(a,b,c,t,s) in enumerate(I.facts):
        if b in ROLES:
            I.walk.setdefault((a,b),[]).append((i,c))
            I.back.setdefault((c,b),[]).append((i,a))
        else:
            I.terminal.setdefault((a,b,s),[]).append(i)
def arms(I,start,roles,mode):
    who=start;selection=[]
    for num in roles:
        if not num:break
        table=I.back if mode=='backward' else I.walk
        poss=table.get((who,ROLES[num]),[])
        if not poss:break
        i,nxt=min(poss,key=lambda e:(I.c[e[0]],e[0]))
        selection.append(i)
        if mode!='local':who=nxt
    return who,selection
def terminal(I,who,num,dates,mode):
    end=TERMS[num]
    status=end if end in ('denied','possible') else 'confirmed'
    rel='visits' if status!='confirmed' else end
    if mode=='nopolarity' and rel=='visits':
        ids=sorted(i for st in ('denied','possible','confirmed') for i in I.terminal.get((who,rel,st),[]))
    else:ids=I.terminal.get((who,rel,status),[])
    if rel=='base':
        if mode=='nodate':return ids[:len(dates)]
        return [i for i in ids if I.when[i] in dates]
    if not ids:return []
    return [min(ids,key=lambda i:(I.c[i],i))]
def execute(key,M,v,I,text):
    people=I.people
    start=next((people[t] for t in rank.words(text) if t in people),None)
    if start is None:return rank.ix(v)
    dates=re.findall(r'\d{4}-\d\d-\d\d',text)
    program,ps=predict(key,M,text,people)
    if key=='marginal':
        prob=np.zeros(len(v))
        for a,b in PREFIXES:
            who,lines=arms(I,start,(a,b),key)
            p=ps[0][0,a]*ps[1][0,b]
            prob[lines]+=p
            for j,w in enumerate(ps[2][0]):
                prob[terminal(I,who,j,dates,key)]+=p*w
        return rank.ix(prob+rank.scale(v)*1e-10)
    who,out=arms(I,start,program[:2],key)
    out+=terminal(I,who,program[2],dates,key)
    return np.array(list(dict.fromkeys(out+list(rank.ix(v)))))
def learn_model(key,seed,lr,tiny):
    if key in GATE:return dict(params=[],voc={},blocks=[],n=0)
    return fit('linear' if key in DECODE else key,seed,lr,tiny)
def name(key,seed,lr):
    return f'{key}_{seed}_{round(lr*1000):03d}'
def evaluate(key,M,histories,variant):
    assert set(map(tuple,M['blocks'])).isdisjoint(histories)
    def engine(_,q,v,I,text):return execute(key,M,v,I,text)
    return bench.run(histories,'atomic',key,variant,
                     engine=controls.evaluate if key in GATE else engine,
                     prepare=None if key in GATE else prepare)
def job(key,seed,lr,stage):
    start=perf_counter();tiny=stage=='tiny'
    M=learn_model(key,seed,lr,tiny)
    train=perf_counter()-start
    p=ROOT/stage/name(key,seed,lr)
    p.parent.mkdir(exist_ok=True,parents=True)
    out={}
    for var in ('plain','paraphrase'):
        R=evaluate(key,M,bench.block(stage),var)
        out[var]=R
    assert all(v['mean']['pres']==v['mean']['full']==1. for v in out.values())
    np.savez(str(p)+'.npz',*M['params'])
    nbytes=sum(a.nbytes for a in M['params'])
    params=sum(a.size for a in M['params']) if key!='nn' else 0
    meta={k:v for k,v in M.items() if k!='params'}
    meta.update(key=key,seed=seed,lr=lr,train_s=train,params=params,parameter_bytes=nbytes,
                vocabulary_bytes=len(json.dumps(M['voc'],separators=(',',':')).encode()),
                modules=[a.size for a in M['params']],stage=stage)
    bench.dump(str(p)+'.json',meta)
    bench.writegz(str(p)+'.gz',out)
    print(key,seed,lr,params,meta['modules'],'unused',meta.get('unused'),round(train,4),
          *[round(r['mean']['b80'],4) for r in out.values()],round(perf_counter()-start,4))
    return meta
if __name__=='__main__':
    signal.alarm(7)
    if sys.argv[1]=='gradient':
        finite()
    else:
        stage,keys,seed,lr=sys.argv[1:]
        assert stage in ('tiny','dev')
        for k in keys.split(','):
            assert k in ALL
            job(k,int(seed),float(lr),stage)
