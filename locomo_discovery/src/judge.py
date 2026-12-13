"""Offline evidence audit. No model inputs, state selection or ranking."""
from common import *
from functools import lru_cache
@lru_cache(16)
def panel(h):
    d=read(BASE/'audit/sets'/f'conv-{h}.json')
    return d['panel']
@lru_cache(16)
def original(h):
    with gzip.open(BASE/'scores/review'/f'conv-{h}.jsonl.gz','rt') as f:return {r['key']:r for r in map(json.loads,f)}
def witnesses(s):
    h=s['h'];arm=s['arm'];src=s.get('base')
    if 'source_key' in s or src=='raw':
        row=original(h)[s.get('source_key','raw/raw/'+str(len(read('sources/conv-'+h+'.json'))).zfill(3))]
        parent=read(f'snap/{h}/raw.json') if src=='raw' else s
        assert row['digest']==parent['sha']
        ev=row['evidence']
    else:
        parent=read(f'snap/{h}/{src}_all.json')
        ev=read(f'review/{h}/{src}_all.json')
    positions=collections.defaultdict(list)
    for j,x in enumerate(s['records']):positions[x].append(j)
    assert not set(positions)-set(parent['records'])
    out={}
    for a,both in ev.items():
        def remap(gs):
            combos=[]
            for g in gs:
                for v in itertools.product(*(positions[parent['records'][r-1]] for r in sorted(g))):
                    if all(i<j for i,j in zip(v,v[1:])):combos.append(v)
            return combos
        out[int(a)]=tuple(remap(gs) for gs in both)
    return out
def grade(paths,start,limit):
    yes=0;no=0;frac=0.;clash=False
    for route in paths:
        count=0
        for a in route:
            pos,neg=start[a]
            if neg<=limit:clash=True
            elif pos<=limit:count+=1
        frac=max(frac,count/len(route))
    return ('E' if frac==1 else 'C' if clash else 'M'),frac
def cases(s):
    ev=witnesses(s);active=[]
    for item in panel(s['h']):
        if item['kind']=='excluded' or item['first']>s['step']:continue
        if item['kind']=='negative' and str(item['benchmark'].get('adversarial_answer','')).strip().lower() in ('not mentioned','no information available',''):continue
        paths=[p['atoms'] for p in item['paths'] if p['first']<=s['step']]
        atoms={a:ev.get(a,([],[])) for a in sorted(set(itertools.chain(*paths)))}
        active.append((item['qid'],item['kind'],item['benchmark']['category'],item['first'],paths,atoms))
    return active
def fullstatus(s):
    return {i:grade(paths,{a:(0 if p else 1,0 if n else 1) for a,(p,n) in atoms.items()},0)[0] for i,kind,cat,first,paths,atoms in cases(s) if kind=='positive'}
def answers(info,order,cost,limit=None):
    """Returns verdicts of support only. order has zero-based passage IDs."""
    sz=len(cost);ub=sz+1;out=[];fails=[]
    for i,kind,cat,first,paths,atoms in info:
        r=order[i];lim=sz if limit is None else int(limit[i]);r=r[:lim]
        rank=np.full(sz,ub,np.int32);rank[r]=np.arange(1,len(r)+1)
        spent=np.r_[0,np.cumsum(cost[r])]
        bounds=[min(k,len(r)) for k in K]+(spent.searchsorted(B,side='right')-1).tolist()
        flags=[]
        for textonly in [True,False]:
            def start(groups):
                if textonly:return 0 if groups else ub
                return min((max(int(rank[v]) for v in g) for g in groups),default=ub)
            starts={a:(start(p),start(n)) for a,(p,n) in atoms.items()}
            for k in ([0] if textonly else bounds):flags.append(grade(paths,starts,k))
        status=''.join(p for p,_ in flags)
        out.append((i,kind,cat,first,status,[round(q,7) for _,q in flags],list(map(int,bounds)),list(map(int,spent[bounds])),{a:[u if u<ub else None for u in b] for a,b in starts.items()}))
    return out
def summarize(records,meta):
    rows=[]
    for kind in ['positive','negative']:
        q=[r for r in records if r[1]==kind]
        if not q:continue
        n=len(q);stored=sum(r[4][0]=='E' for r in q)
        for ix,cut in enumerate(CUTS):
            ok=sum(r[4][ix]=='E' for r in q)
            lost=sum(r[4][ix]!='E' and r[4][0]=='E' for r in q)
            missing=sum(r[4][ix]!='E' and r[4][0]=='M' for r in q)
            conflict=n-ok-lost-missing
            partial=sum(r[4][ix]!='E' and 0<r[5][ix]<1 for r in q)
            rows.append(dict(**meta,kind=kind,cut=cut,n=n,ok=ok,rate=100*ok/n,stored=stored,missing=missing,conflict=conflict,lost=lost,partial=partial,fraction=100*sum(r[5][ix] for r in q)/n,
                             returned=np.mean([r[6][ix-1] for r in q]) if ix else 0,spent=np.mean([r[7][ix-1] for r in q]) if ix else 0))
    return rows
