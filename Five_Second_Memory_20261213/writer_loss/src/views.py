from common import *
from functools import lru_cache
import memory,spans,judge,contextlib
D=Path(os.environ['ORIGIN'])
def gzread(p):
    with gzip.open(p,'rt') as f:return list(map(json.loads,f))
def gzsave(p,items):
    p=Path(p);p.parent.mkdir(exist_ok=True,parents=True);tmp=p.with_suffix('.tmp')
    with gzip.open(tmp,'wt',compresslevel=2) as f:
        for v in items:f.write(json.dumps(v,ensure_ascii=False)+'\n')
    tmp.replace(p)
def trace(h,k):return gzread(f'traces/{h}/{k}.jsonl.gz')
def records(h,k):
    t=trace(h,k);s=''.join(v['delta'] for v in t)
    assert t[-1]['sha']==sha(s)
    return memory.passages(memory.unpack(s))
def channels(k):
    stem=k.split('-')[0]
    if stem=='Atomic':return ['atom']
    if stem=='Raw':return ['raw']
    if stem=='E0':return ['event']
    return ['event','atom' if stem in ['Joint','E2A','E3A','AtomExtra','Prop','Absent'] else 'raw']
@lru_cache(maxsize=18)
def original(h,a):
    s=read(D/f'snap/{h}/{a}_all.json')
    with contextlib.chdir(D):return s['records'],judge.witnesses(s)
def remap(h,k,x):
    positions=collections.defaultdict(list)
    for j,v in enumerate(x):positions[v].append(j)
    mapped=collections.defaultdict(lambda:[set(),set()]);seen=set()
    for a in channels(k):
        v,u=original(h,a);seen.update(v)
        for j,pn in u.items():
            for z,groups in enumerate(pn):
                for g in groups:
                    for arr in itertools.product(*(positions[v[i]] for i in g)):
                        if all(i<t for i,t in zip(arr,arr[1:])):mapped[j][z].add(arr)
    assert not set(x)-seen
    return {a:(sorted(p),sorted(n)) for a,(p,n) in mapped.items()}
def cases(h,k,x):
    ev=remap(h,k,x);out=[]
    for t in judge.panel(h):
        if t['kind']=='excluded':continue
        if t['kind']=='negative' and str(t['benchmark'].get('adversarial_answer','')).strip().lower() in ('not mentioned','no information available',''):continue
        paths=[a['atoms'] for a in t['paths']]
        atm={a:ev.get(a,([],[])) for a in sorted(set(itertools.chain(*paths)))}
        out.append((t['qid'],t['kind'],t['benchmark']['category'],t['first'],paths,atm))
    return out
def lifetime(h,k,x,info,tr):
    # Only inspect records present by a given update, even with later alternative routes.
    by={t['qid']:t for t in judge.panel(h)}
    steps=[v['t'] for v in tr for _ in memory.passages(memory.unpack(v['delta']))]
    # Deltas need not carry a date header when two sessions share a date.
    if len(steps)!=len(x):
        t='';steps=[]
        for a in tr:
            t+=a['delta'];n=len(memory.passages(memory.unpack(t)))
            steps.extend([a['t']]*(n-len(steps)))
    assert len(steps)==len(x)
    out=[]
    for q,kind,cat,first,paths,atm in info:
        if kind!='positive':continue
        starts={a:[min((max(steps[i] for i in g) for g in gs),default=10**6) for gs in both] for a,both in atm.items()}
        trace0=''
        for t in range(first,tr[-1]['t']+1):
            eligible=[z['atoms'] for z in by[q]['paths'] if z['first']<=t]
            trace0+=judge.grade(eligible,starts,t)[0]
        out.append(dict(h=h,name=k,q=q,first=first,trace=trace0))
    return out
def boot(v):
    a=np.asarray(v,dtype=float);assert len(a)
    rg=np.random.default_rng(9101)
    d=a[rg.integers(0,len(a),(20000,len(a)))].mean(1)
    return dict(diff=a.mean(),lo=np.percentile(d,2.5),hi=np.percentile(d,97.5),wins=int(sum(a>1e-8)))
def avg(g,key):return float(np.mean([float(r[key]) for r in g]))
def pct(v):return float(np.mean(v)*100)
