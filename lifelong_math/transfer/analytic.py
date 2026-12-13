"""Offline-only analytical controls. The benchmark annotations never reach rank.py."""
from stream import *
from admission import *
import csv,itertools,math,statistics
from collections import defaultdict
from functools import lru_cache

def load(p):return json.loads(Path(p).read_text())
def save(p,rs):
    p=Path('runs',p+'.csv');p.parent.mkdir(exist_ok=True,parents=True)
    rows=list(rs)
    if not rows:return
    q=p.with_suffix('.tmp')
    with q.open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader()
        for r in rows:w.writerow({k:round(v,9) if isinstance(v,float) else v for k,v in r.items()})
    q.replace(p)
def group(rows,fields):
    out=defaultdict(list)
    for r in rows:out[tuple(r[k] for k in fields.split())].append(r)
    return out.items()
def means(rows,fields):
    return {k:statistics.fmean(v) if v else '' for k in fields.split() for v in [[x[k] for x in rows if x[k]!='']]}
def classified(split):
    for lab in map(json.loads,(OLD/'offline'/f'{split}.jsonl').open()):
        j=lab['case'];x=load(f'runs/order/{j}.json');ids=x['order']
        if lab['abstain']:flag='abstain'
        elif not set(lab['targets'])<=set(ids) or not {v[0] for v in lab['marked']}<=set(ids):flag='future'
        else:flag='eligible'
        yield j,lab,x,flag

@lru_cache(40000)
def shuffle_prob(sizes,m,p):
    """Exact probability under uniform exchange of m marked positions across fixed group sizes."""
    if not m:return 1.
    if m==1:return p
    if len(sizes)==1:return p
    ways=[1.0]+[0.0]*m
    for size in sizes:
        coeff=[1.]+[p*math.comb(size,k) for k in range(1,min(m,size)+1)]
        for v in range(m,0,-1):
            ways[v]+=sum(ways[v-u]*coeff[u] for u in range(1,min(v,size)+1))
    return ways[m]/math.comb(sum(sizes),m)
def marks(lab,order):
    m=[(order.index(s),t) for s,t in lab['marked']]
    target=[order.index(s) for s in lab['targets']]
    return m,target
def estimate(j,lab,order,sizes,split,policy):
    m,target=marks(lab,order)
    total=len(m);per=Counter(s for s,_ in m);d=len(per)
    groups=len({(s,t//2) for s,t in m})
    assert total>=d>=1
    for p in P:
        control=shuffle_prob(tuple(sorted(sizes)),total,p)
        shuff=math.prod(shuffle_prob((2,)*(sizes[s]//2)+(1,)*(sizes[s]%2),r,p) for s,r in per.items())
        indep=p**total;session=p**d
        a=math.prod(1-(1-p)**sizes[s] for s in target);b=p**len(target)
        assert indep-1e-9<=control<=p+1e-9 and a+1e-9>=b
        yield dict(split=split,pop=policy,case=j,p=p,r=total,d=d,multi=int(total>d),
                   independent=indep,session=session,pairs=p**groups,shuffled=shuff,random_global=control,
                   benefit=session-indep,net=session-control,pair_net=p**groups-shuff,or_indep=a,or_session=b,
                   or_delta=b-a)
def run():
    rows=[];diag=[]
    for split in ['dev','test']:
        for j,lab,x,flag in classified(split):
            shape=load(f'runs/shape/{j}.json');ids=x['order'];all_sizes=x['release_size']
            diag.append(dict(case=j,split=split,type=lab['category'],flag=flag,
                sessions=len(all_sizes),pre_clock=len(ids),marks=len(lab['marked']),targets=len(lab['targets'])))
            if flag=='abstain':continue
            rows.extend(estimate(j,lab,list(range(len(all_sizes))),all_sizes,split,'release'))
            if flag=='eligible':rows.extend(estimate(j,lab,ids,shape['blocks'],split,'clock'))
    save('eligibility',diag);save('exact',rows)
    summary=[]
    for (split,pop,p),g in group(rows,'split pop p'):
        for s,subset in [('all',g),('r=d',[v for v in g if v['r']==v['d']]),('r>d',[v for v in g if v['r']>v['d']])]:
            if subset:summary.append(dict(split=split,pop=pop,p=p,stratum=s,n=len(subset),**means(subset,'r d independent session pairs shuffled random_global benefit net pair_net or_indep or_session or_delta')))
    save('exact_summary',summary)
    for item in summary:
        if item['split']=='test' and item['p']==.5:print(item)
    print('Population',Counter((r['split'],r['flag']) for r in diag))
if __name__=='__main__':run()
