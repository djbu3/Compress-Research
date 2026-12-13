"""Study 10. All rankers consume only the archived deployment packets, question and scores."""
from retrieval import *
from pathlib import Path
import itertools,resource,time,random
root=Path('analysis/retrieval')
t0=now();cpu=time.process_time()
buckets=[64,96,128,192,256,384]
ref='source_recent_ce'
def clocks(s):
    return set(re.findall(r"\b(?:\d{1,2}(?::\d\d)?\s*[ap]\.?m|\d{1,2}:\d\d|day|date|hour|when|time|early|late|earlier|later|tonight|today|tomorrow|morning|evening|afternoon|(?:mon|tues|wednes|thurs|fri|satur|sun)day)\b",s.lower()))
def policies(d,q,r,h):
    xs=d['raw'];n=len(xs)
    seq=list(range(n))
    seed=hashlib.sha256(h.encode()).hexdigest()
    rand=seq[:];random.Random(seed).shuffle(rand)
    bare=[re.sub(r'^\[\d+\] *','',x) for x in xs]
    base=np.zeros(n)
    for j,i in enumerate(r['raw']['ce']):base[i]=1/(j+3)
    recent=np.array([1/(n-i+2) if i>=n-4 else 0 for i in seq])
    prior=base+recent
    def edges(kind,conditional=True):
        order=r[kind]['ce'][:6] if conditional else list(reversed(range(len(d[kind]))))[:6]
        return [sorted(set(refs(d[kind][i]))&set(seq)) for i in order]
    def vote(E):
        v=np.zeros(n)
        for j,g in enumerate(E):v[g]+=1/(j+3)
        return v
    E=edges('versions')
    v=vote(E);uncond=vote(edges('versions',False))
    cv=np.array([1/3 if clocks(q) and clocks(t) else 0 for t in bare])
    P={'first':seq,'random':rand,'recent':seq[::-1],'single_bm':rank(bm(bare,q)),'raw_bm':r['raw']['bm'],
       'raw_ce':r['raw']['ce'],'ce_stop':r['raw']['ce'],ref:rank(prior),'earliest_bonus':rank(base+recent[::-1]),
       'raw_clock':rank(prior+cv),'route':rank(prior+v),'no_recency':rank(base+v),'shuffled':rank(prior+v[rand]),
       'unconditional':rank(prior+uncond),'event_route':rank(prior+vote(edges('event'))),
       'atom_route':rank(prior+vote(edges('atom')))}
    P['bundle']=P['route']
    for name in P:assert sorted(P[name])==seq
    return P,E, bool(clocks(q))
def chosen(order,C,B,name,E):
    used=[]
    for i in order:
        if i in used:continue
        if C[i]>B:
            if name=='ce_stop':break
            continue
        used.append(i);B-=C[i]
        if name=='bundle':
            g=next((g for g in E if i in g),[])
            rest=[j for j in g if j not in used]
            price=sum(C[j] for j in rest)
            if price<=B:used+=rest;B-=price
    return used
def price(C,s):return sum(C[j] for j in s)
def contained(paths,ids):return int(any(p<=ids for p in paths))
def keyset(g,k='paths'):return [frozenset(p) for p in g[k]]
def score(g,C,ids,B):
    P=keyset(g);s=set(ids)
    present=[p for p in P if p<=s]
    narrow=min(map(len,P));cost_min=min(price(C,p) for p in P)
    score=dict(contain=int(bool(present)),exact=int(s in P),top1=int(set(ids[:1]) in P and bool(ids)),
               top2=int(set(ids[:2]) in P and len(ids)>=2),prefix=int(any(set(ids[:len(p)])==p for p in P)),
               precision1=int(bool(ids) and ids[0] in set.union(*(set(p) for p in P))),oracle_k=int(set(ids[:narrow]) in P),
               frac=max(len(p&s)/len(p) for p in P),review=contained(keyset(g,'review_paths'),s),
               feasible=int(cost_min<=B),joint=int(narrow>=2),cost=price(C,s),turns=len(s))
    return score
def checks():
    assert contained([{0,2}],{0,1})==0
    assert contained([{0,2},{1}],{1})==1
    assert chosen([0,1],[100,15],50,'route',[])==[1]
    assert not chosen([0,1],[100,15],50,'ce_stop',[])
    assert chosen([0,1,2],[10]*3,20,'bundle',[[0,2]])==[0,2]
checks()
G=read('data/gold.json');Q=read('queries.json')
P=read('results/packets.json.gz');R=read('results/ranks.json.gz')
ctx=read('contexts.json');keys=read('lookup.json')
data={h:decode(bytes.fromhex(p['joint']))|decode(bytes.fromhex(p['atom']))|decode(bytes.fromhex(p['event'])) for h,p in P.items()}
D={};captured=0
for i,q in Q.items():
    if i not in G or G[i]['mode']=='ASK':continue
    h=q['history'];d=data[h]
    C=[cost((x+'\n').encode()) for x in d['raw']]
    p,e,clock=policies(d,q['turn'],R[i],h)
    D[i]=(h,d['raw'],C,p,e,clock)
assert len(D)==76
print('load, reconstruction and ordering',now()-t0)
timings=[];details=[];losses=[]
for B in buckets:
    t=now()
    for i,(h,xs,C,p,e,clock) in D.items():
        g=G[i]
        for method,order in p.items():
            ids=chosen(order,C,B,method,e)
            if B==192 and method in keys[i]:
                u='Earlier memory\n'+text(xs[j] for j in sorted(ids))+'\nNew request\n'+Q[i]['turn']
                assert ctx[keys[i][method]]==u,(method,i)
                captured+=1
            res=score(g,C,ids,B)
            details.append(dict(id=i,h=h,panel=h[0],kind=g['kind'],B=B,m=method,clock=int(clock),ids=' '.join(map(str,ids)),**res))
            if B==192:
                active=[k for k in keyset(g) if k<=set(ids)]
                crit=set.intersection(*(set(p) for p in active)) if active else set()
                diff=[j for j in ids if active and not contained(keyset(g),set(ids)-{j})]
                assert set(diff)==crit
                losses.append(dict(id=i,panel=h[0],m=method,active=len(active),annotated=len(keyset(g)),n=len(ids),
                   critical=len(crit),ids=' '.join(map(str,diff)),any_loss=int(bool(crit)),frac_loss=len(crit)/len(ids) if ids else 0))
    timings.append(dict(B=B,wall=now()-t))
assert captured==76*6,captured
summary=[]
for (B,m),chunk in group(details,'B m').items():
    for panel,F in [('all',chunk)]+[(k[0],v) for k,v in group(chunk,'panel').items()]+[('need2',[r for r in chunk if r['joint']]),('clock',[r for r in chunk if r['clock']])]:
        if F:summary.append(dict(B=B,m=m,panel=panel,n=len(F),**means(F,'contain exact top1 top2 prefix precision1 oracle_k frac review feasible cost turns')))
table(root/'details.csv',details);table(root/'summary.csv',summary);table(root/'drop.csv',losses)
print('context matches',captured,'sweep s',timings)
paired=[];lookup={(r['id'],r['B'],r['m']):r for r in details}
for m,base in [('raw_ce','raw_bm'),('raw_bm','single_bm'),(ref,'raw_ce'),('recent','raw_ce'),('route',ref),
               ('event_route',ref),('atom_route',ref),('shuffled',ref),('unconditional',ref),('route','unconditional'),
               ('route','shuffled'),('route','no_recency'),('bundle','route'),('raw_clock',ref),('ce_stop','raw_ce')]:
    for panel in ['all','n','t','a','need2','clock']:
        if panel=='need2' and m not in ('bundle','route',ref):continue
        if panel=='clock' and m!='raw_clock':continue
        first=[r for r in details if r['m']==m and r['B']==192 and (panel=='all' or r['panel']==panel or (panel=='need2' and r['joint']) or (panel=='clock' and r['clock']))]
        if not first:continue
        for outcome in ['contain','prefix']:
            ds=[r[outcome]-lookup[r['id'],192,base][outcome] for r in first]
            blocks=[avg(r[outcome]-lookup[r['id'],192,base][outcome] for r in items) for items in group(first,'h').values()]
            paired.append(dict(m=m,base=base,panel=panel,outcome=outcome,n=len(ds),h=len(blocks),plus=ds.count(1),minus=ds.count(-1),**interval(blocks)))
table(root/'paired.csv',paired)
dpanel=[]
for panel in 'nt':
    rows1=[r for r in details if r['panel']==panel and r['m']==ref and r['B']==192]
    dpanel.append([avg(r['contain']-lookup[r['id'],192,'raw_ce']['contain'] for r in items) for items in group(rows1,'h').values()])
rng=np.random.default_rng(86171)
z=[np.array(d)[rng.integers(len(d),size=(10000,len(d)))].mean(1) for d in dpanel]
print('interaction n - t',avg(dpanel[0])-avg(dpanel[1]),np.percentile(z[0]-z[1],[2.5,97.5]))
cases=[]
for (h,),items in group([dict(h=r[0],i=i) for i,r in D.items() if i.startswith('t')],'h').items():
    x,y=(r['i'] for r in items)
    _,xs,C,_,_,_=D[x];X,Y=keyset(G[x]),keyset(G[y])
    lo=max(min(price(C,p) for p in X),min(price(C,p) for p in Y))
    hi=min(price(C,p|q) for p,q in itertools.product(X,Y))
    assert lo<=hi
    for m in D[x][3]:
        for tag,B in [('lo',lo),('edge',hi-1),('hi',hi),('main',192)]:
            def get(i):
                _,_,C,p,e,_=D[i];return set(chosen(p[m],C,B,m,e))
            s,t=get(x),get(y);a=contained(X,s);b=contained(Y,t)
            if B<hi and s==t:assert a+b<=1
            if m in ('recent','random','first'):assert s==t
            cases.append(dict(history=h,m=m,lo=lo,hi=hi,tag=tag,B=B,informative=int(lo<=B<hi),same=int(s==t),
                              hits=a+b,both=a*b,exact_both=int(s in X and t in Y)))
table(root/'twins.csv',cases)
table(root/'runtime.csv',timings)
print('overall s',now()-t0,'cpu s',time.process_time()-cpu,'peak KiB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
