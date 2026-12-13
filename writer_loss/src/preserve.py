"""Causal writing. No benchmark queries, answers, ledgers or inactive records."""
from risk import *
from functools import lru_cache
from codec import snapshot_bytes
RATIOS=[25,50,85]
def policies(wave):
    if wave=='control':
        yield from [('E0',0),('Atomic',0),('Raw',0),('Joint',0)]
        for m in ('E1','novel','shuffle','short','AtomExtra'):
            for r in (RATIOS if m in ('E1','novel','shuffle') else [50]):yield m,r
    if wave=='real':
        for m in ('E2','E3','Pre'):
            for r in (RATIOS if m!='Pre' else [50]):yield m,r
        yield 'E2',-1
    if wave=='atom':
        for m in ('E2A','E3A'):
            for r in RATIOS:yield m,r
        yield 'E2A',-1
    if wave=='seed':
        for r in RATIOS:yield 'E4',r
        yield 'Graph',50
        yield 'E5R',50
    if wave=='last':
        for r in RATIOS:yield 'E5',r
        yield 'Pre5',50
    if wave=='prop':
        yield 'Prop',50
        yield 'Absent',50
    if wave=='extra':
        for m in ('Unpriced','Long','MassRisk','Mass'):yield m,50
    if wave=='all':
        for key in ('control','real','atom','seed','last','extra','prop'):yield from policies(key)
def tag(m,r):return m if r==0 else m+'-'+('all' if r<0 else str(r))
@lru_cache(None)
def models(k):return read(f'models/{k}.json')
def choose(s,m,r,calls=None):
    if m in ('E0','Atomic','Raw','Joint'):
        return (s['event']+s['atom'] if m=='Joint' else s[dict(E0='event',Atomic='atom',Raw='raw')[m]]),[],0,0
    kind='atom' if m in ('AtomExtra','E2A','E3A','Prop','Absent') else 'raw'
    pool=s[kind];base=s['event'];cost=memory.tokens(memory.pack(base));limit=cost*r//100 if r>=0 else None
    if m in ('E2','E2A'):
        assert calls is not None and len(calls)==len(pool)
        z=[t['p'][0] if t['y']=='M' else -1 for t in calls]
    else:
        f=features(s,kind)
        if m in ('E1','novel','shuffle','short'):z=[u[m] for u in f]
        elif m=='AtomExtra':z=[v['novel'] for v in f]
        elif m in ('Prop','Absent'):
            from proposals import proposed
            pairs=proposed(s)
            z=predict(pairs,models(m)) if m=='Prop' else [u['count'] for u in pairs]
        elif m in ('Unpriced','Long','MassRisk','Mass'):
            scale=np.sqrt([a['cost']+8 for a in f])
            count=np.array([a['pre'][7] for a in f])
            if m=='Long':z=scale*[a['cost'] for a in f]
            elif m=='Unpriced':z=scale*predict(f,models('E3'))
            elif m=='MassRisk':z=count*predict(f,models('E3'))
            else:z=count
        else:z=predict(f,models(m))
    C=[price(t) for t in pool]
    keep=[];sumcost=0
    def priority(i):
        value=z[i]/math.sqrt(C[i]+8)
        return -C[i] if m=='Long' else -value
    for i in sorted(range(len(pool)),key=lambda i:(priority(i),i)):
        if z[i]<0 or (limit is not None and sumcost+C[i]>limit):continue
        keep.append(i);sumcost+=C[i]
    lines=base+[pool[i] for i in sorted(keep)]
    assert memory.tokens(memory.pack(lines))-cost==sumcost
    return lines,sorted(keep),limit,sumcost
def update(state,s,m,r,marks=None):
    """A writer invocation operates only on the live state and incoming session."""
    lines,keep,limit,spent=choose(s,m,r,marks)
    old=memory.unpack(state)
    new=memory.pack(old+lines)
    assert new.startswith(state) and memory.unpack(new)==old+lines
    return new,keep,limit,spent
def run(h,sessions,m,r):
    import gzip
    name=tag(m,r);path=Path('traces',h,name+'.jsonl.gz')
    if path.exists():return
    path.parent.mkdir(exist_ok=True,parents=True)
    if m in ('E2','E2A'):
        kind='raw' if m=='E2' else 'atom'
        from learn import labels
        lab=labels('real',kind)
    if m in ('E3','Pre','E3A','E4','E5','E5R','Graph','Pre5'):models(m)
    text='';tr=[]
    for s in sessions:
        marks=[lab[s['id'],j] for j in range(len(s[kind]))] if m in ('E2','E2A') else None
        t=now();n,ix,L,spent=update(text,s,m,r,marks)
        latency=(now()-t)*1000
        tr.append(dict(h=h,name=name,t=s['session'],prior=sha(text),sha=sha(n),delta=n[len(text):],selected=ix,allowance=L,spent=spent,ms=latency,
         tokens=memory.tokens(n),body=len(n.encode()),verify=len(marks or []),verify_tokens=sum(u['n']+1 for u in marks or [])))
        text=n
    tr[-1]['packed']=len(snapshot_bytes(text))
    with gzip.open(path.with_suffix('.tmp'),'wt',compresslevel=2) as f:
        for a in tr:f.write(json.dumps(a,ensure_ascii=False)+'\n')
    path.with_suffix('.tmp').replace(path)
def make(wave,cohort):
    rows=read('data/real.json')
    for h in ids(cohort):
        v=[s for s in rows if s['id'].split('-')[0]==h]
        for m,r in policies(wave):run(h,v,m,r)
        log(wave,h,len(v))
if __name__=='__main__':make(*sys.argv[1:])
