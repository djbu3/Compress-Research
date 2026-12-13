"""Post hoc score-vs-singleton analysis, private evaluation only.

Run with ./run diagnostics/targets.py [--teacher raw atom] [--synthetic] [--controls].
No examples, links, choices, or labels saved. Frozen policies run before joining
any outcomes. Only aggregates over entire histories and their pool leave here.
"""
from opportunity import sets, oracle
from diagnose import read, load, export, ROOT, D, HIST, FINAL, memory, json, np, replay, grade, defaultdict, gzip
from pathlib import Path
import math, argparse, itertools
from collections import Counter
from risk import features, predict
from preserve import choose, tag
from views import boot

def gzrows(p):
    with gzip.open(p, 'rt') as f:
        return [json.loads(s) for s in f]

def score(sessions,h,a,teachers,synthetic,controls):
    """Frozen ranking, independent of oracle and outcomes."""
    checks=a in teachers
    methods=['shuffle','short','E1','novel','Pre','E3'] if a=='raw' else ['AtomExtra']
    key='E2' if a=='raw' else 'E2A'
    if checks:
        methods.append(key)
        if a=='atom' and Path('models/E3A.json').exists():methods.append('E3A')
    extra=['E4','Graph','E5R','E5','Pre5'] if synthetic and a=='raw' else []
    methods+=extra
    if controls and a=='raw':methods+=['Unpriced','Long','MassRisk','Mass']
    if controls and a=='atom' and Path('models/Prop.json').exists():methods+=['Prop','Absent']
    models={k:read(Path('models',k+'.json')) for k in methods if k in ['Pre','E3','E3A']+extra}
    if 'Prop' in methods:
        from proposals import proposed
        prop=read(Path('models/Prop.json'))
    rows=[];purchase=defaultdict(list)
    for j,s in enumerate(sessions):
        uid=s['id'];assert uid==f'{h}-{j+1:03}'
        lab=[teachers[a][uid,i] for i in range(len(s[a]))] if checks else None
        fs=features(s,a)
        start=len(rows)
        limit=memory.tokens(memory.pack(s['event']))//2
        probs={k:predict(fs,m) for k,m in models.items()}
        if 'Prop' in methods:
            pairs=proposed(s)
            probs.update(Prop=predict(pairs,prop),Absent=[t['count'] for t in pairs])
        for i,f in enumerate(fs):
            row=dict(h=h,uid=uid,i=i,line=len(rows),cost=f['cost'],
                     eligible=f['cost']<=limit,
                     y=lab[i]['y'] if checks else '?', pred={}, rank={}, chosen={})
            for k in methods:
                if k==key:v=lab[i]['p'][0]
                elif k=='Long':v=f['cost']
                elif k=='Unpriced':v=probs['E3'][i]
                elif k=='Mass':v=f['pre'][7]
                elif k=='MassRisk':v=f['pre'][7]*probs['E3'][i]
                elif k in probs:v=probs[k][i]
                else:v=f['novel' if k=='AtomExtra' else k]
                row['pred'][k]=v
                row['rank'][k]=v/math.sqrt(f['cost']+8) if k!=key or row['y']=='M' else -1
                if k in ('Long','Unpriced'):row['rank'][k]=v
            rows.append(row)
        for k in methods:
            for r in ([50,-1] if k==key else [50]):
                name=tag(k,r)
                _,chosen,cap,spent=choose(s,k,r,lab if k==key else None)
                assert cap is None or spent<=cap==limit
                idx=set(chosen);purchase[name].append([chosen,spent])
                for item in rows[start:]:item['chosen'][name]=item['i'] in idx
    for name,choices in purchase.items():
        p=ROOT.parent/'traces'/h/(name+'.jsonl.gz')
        if p.exists():
            assert choices==[[m['selected'],m['spent']] for m in gzrows(p)],(h,name)
    return rows,methods,list(purchase)

def shared_cap(rows,base,session):
    """Upper bound for unique singleton-repaired queries with SHARED session budgets.

    Only repeated targets can couple two local choices. The DP keeps one best
    solution for each subset of these targets. Conflicts are checked separately
    on its witness. No selected subsets are ever persisted.
    """
    by=defaultdict(list)
    for r in rows:
        if r['eligible'] and r['hit']:by[session[r['line']]].append(r)
    freq=Counter(q for g in by.values() for r in g for q in r['hit'])
    rep={q for q,n in freq.items() if n>1}
    dp={frozenset():(0,0,())}
    for j,g in by.items():
        choices=[]
        for n in range(len(g)+1):
            for choice in itertools.combinations(g,n):
                tokens=sum(r['cost'] for r in choice)
                if tokens>base[j]//2:continue
                qs=frozenset(q for r in choice for q in r['hit'])
                choices.append((qs&rep,len(qs-rep),tokens,tuple(r['line'] for r in choice)))
        out={}
        for done,(n,c,t) in dp.items():
            for add,dn,dc,dt in choices:
                key=done|add
                out[key]=max((n+dn,c-dc,t+dt),out.get(key,(-1,0,())))
        dp=out
    bound,neg_cost,ix=max((n+len(key),c,t) for key,(n,c,t) in dp.items())
    return set(ix), dict(positive_sessions=len(by),max_local=max(map(len,by.values()),default=0),
                         candidates=sum(map(len,by.values())),unique=len(freq),repeated=len(rep),
                         singleton_bound=bound,lines=len(ix),cost=-neg_cost)

def evaluate(sessions,h,a,teachers,oracle_table,synthetic,controls):
    rows,methods,names=score(sessions,h,a,teachers,synthetic,controls)
    side,session,price,base=sets(h,a)
    assert len(rows)==len(price)
    for c in [a,'event']:
        assert memory.passages([x for s in sessions for x in s[c]])==read(D/f'snap/{h}/{c}_all.json')['records']
    for z in rows:
        i=z['line'];assert z['cost']==price[i] and z['uid']==sessions[session[i]]['id']
        z['hit']=set();z['path']=set()
    ev,_=replay(h,'event')
    panel=[v for v in read(D/f'frozen/audit/sets/conv-{h}.json')['panel'] if v['kind']=='positive']
    before=set()
    for u in panel:
        q=(h,u['qid']);paths=u['paths']
        marks={i:ev.get(i,(FINAL+1,FINAL+1)) for route in paths for i in route['atoms']}
        if grade(paths,marks)[0]=='E':
            before.add(q);continue
        options=oracle(paths,marks,side,session,price,base)
        for o in options:
            assert o
            for i in o:
                if len(o)==1:rows[i]['hit'].add(q)
                if all(sum(price[x] for x in o if session[x]==j)<=base[j]//2 for j in {session[y] for y in o}):
                    rows[i]['path'].add(q)
        for ratio in ['0.5','unlimited']:
            ok=any(len(o)==1 and (ratio=='unlimited' or rows[next(iter(o))]['eligible']) for o in options)
            assert ok==oracle_table[h,q[1],a,ratio]
    after={};pools={'all':rows}
    if a in teachers:pools['M']=[r for r in rows if r['y']=='M']
    ceilings={k:shared_cap(g,base,session) for k,g in pools.items()}
    for name in names+list(ceilings):
        idx=ceilings[name][0] if name in ceilings else {r['line'] for r in rows if r['chosen'][name]}
        support={}
        for u in panel:
            for path in u['paths']:
                for i in path['atoms']:
                    if i in support:continue
                    support[i]=tuple(1 if ev.get(i,(FINAL+1,FINAL+1))[j]<=FINAL or any(g<=idx for g in groups) else FINAL+1
                                     for j,groups in enumerate(side.get(i,[[],[]])))
        after[name]={(h,u['qid']) for u in panel if grade(u['paths'],support)[0]=='E'}
        p=ROOT.parent/'out'/'lifetime'/h/(name+'.gz')
        if p.exists():
            assert after[name]=={(h,r['q']) for r in gzrows(p) if r['trace'][-1]=='E'},(h,name)
    limits=[]
    for label,(witness,bound) in ceilings.items():
        singleton=set().union(*(r['hit'] for r in rows if r['line'] in witness))
        assert len(singleton)==bound['singleton_bound']
        actual=after.pop(label)
        limits.append(dict(arm=a,h=h,label=label,**bound,realized=len(singleton&actual),
                           blocked=len(singleton-actual),lost=len(before-actual),
                           incidental_multi=len(actual-before-singleton)))
    return rows, methods, names, before, after, len(panel),limits

def count(rows, outcome='hit'):
    groups=[r[outcome] for r in rows]
    lengths=[len(g) for g in groups]
    return dict(lines=len(rows), tokens=sum(r['cost'] for r in rows), opportunities=sum(t>0 for t in lengths),
                opportunity_tokens=sum(r['cost'] for r in rows if r[outcome]),
                links=sum(lengths),questions=len(set().union(*groups)),
                rate=sum(t>0 for t in lengths)/len(rows) if rows else '')

def wins(rows,f,y):
    zero=np.sort([f(v) for v in rows if not y(v)]);one=[f(v) for v in rows if y(v)]
    n=len(zero)*len(one)
    w=np.searchsorted(zero,one,'left').sum()+np.searchsorted(zero,one,'right').sum()
    return w/2,n

def ratio(w,n):return w/n if n else ''

def roc(rows,score,outcome):
    by=defaultdict(list)
    for r in rows:by[r['uid']].append(r)
    val=[wins(g,score,outcome) for g in by.values()]
    length=defaultdict(list)
    for r in rows:length[r['cost']].append(r)
    matched=[wins(g,score,outcome) for g in length.values()]
    # Expected number of sessions whose highest-scoring turn is positive
    # under uniform tie-breaking. No memories constructed by this diagnostic.
    top=0.
    for g in by.values():
        mx=max(score(r) for r in g)
        if mx>=0:top+=np.mean([outcome(r) for r in g if score(r)==mx])
    return dict(auc=ratio(*wins(rows,score,outcome)),within=ratio(sum(t for t,n in val),sum(n for t,n in val)),
                sessions=sum(n>0 for _,n in val),matched_cost=ratio(sum(w for w,n in matched),sum(n for w,n in matched)),
                cost_pairs=sum(n for _,n in matched),top_expected=top)

def run(teachers,synthetic,controls):
    # Compare shared-cap DP to explicit enumeration, including repeated targets.
    import random
    rng=random.Random(2810)
    for _ in range(50):
        n=8;session={i:rng.randrange(3) for i in range(n)}
        base=[rng.randint(10,20) for _ in range(3)]
        rows=[]
        for i in range(n):
            c=rng.randint(1,9)
            rows.append(dict(line=i,cost=c,eligible=c<=base[session[i]]//2,hit=set(rng.sample(range(5),rng.randrange(3)))))
        _,result=shared_cap(rows,base,session)
        best=(-1,0)
        for mask in range(1<<n):
            subset=[r for r in rows if mask>>r['line']&1]
            if all(sum(r['cost'] for r in subset if session[r['line']]==j)<=base[j]//2 for j in range(3)):
                best=max(best,(len(set().union(*(r['hit'] for r in subset))),-sum(r['cost'] for r in subset)))
        assert (result['singleton_bound'],-result['cost'])==best
    assert roc([dict(uid='a',s=0,y=True,cost=1),dict(uid='a',s=0,y=False,cost=1),dict(uid='b',s=-1,y=False,cost=2)],
               lambda v:v['s'],lambda v:v['y'])==dict(auc=.75,within=.5,sessions=1,matched_cost=.5,cost_pairs=1,top_expected=.5)
    p=ROOT.parent
    meta={(r['h'],int(r['q']),r['arm'],r['ratio']):bool(int(r['one'])) for r in load(ROOT/'oracle.csv')}
    labels={}
    for a in teachers:
        with (p/f'gpu/labels/real_{a}.jsonl').open() as f:labs=list(map(json.loads,f))
        labels[a]={(r['id'],r['i']):r for r in labs};assert len(labs)==len(labels[a])
    streams=read(p/'data/real.json')
    roc_rows=[];labels_rows=[];outcomes=[];diffs=[];bounds=[]
    for a in ['raw','atom']:
        allrows=[];old=set();new=defaultdict(set);n=0
        for h in HIST+('pooled',):
            if h=='pooled':rows,before,after,N=allrows,old,new,n
            else:
                sessions=[s for s in streams if s['id'].startswith(h+'-')]
                rows,methods,names,before,after,N,bound=evaluate(sessions,h,a,labels,meta,synthetic,controls)
                bounds.extend(bound)
                allrows.extend(rows);old.update(before);n+=N
                for k,v in after.items():new[k].update(v)
            for scope,sub in [('all',rows),('fits50',[r for r in rows if r['eligible']])]:
                for name in ['all']+(['M','E','N'] if a in labels else []):
                    g=[r for r in sub if name=='all' or r['y']==name]
                    lbl=dict(arm=a,h=h,scope=scope,label=name,**count(g))
                    if scope=='fits50':
                        tmp=count(g,'path')
                        lbl.update(any_minimal_path=tmp['opportunities'],any_minimal_rate=tmp['rate'])
                    else:lbl.update(any_minimal_path='',any_minimal_rate='')
                    labels_rows.append(lbl)
                for k in methods:
                    for pred in ['pred','rank']:
                        def f(z):return z[pred][k]
                        for outcome in ['hit']+(['M'] if a in labels else []):
                            def y(z):return bool(z['hit']) if outcome=='hit' else z['y']=='M'
                            auc=roc(sub,f,y)
                            out=dict(arm=a,h=h,scope=scope,method=k,score=pred,target=outcome,**auc)
                            roc_rows.append(out)
            for k in names:
                take=[r for r in rows if r['chosen'][k]]
                assert k.endswith('-all') or all(r['eligible'] for r in take)
                hits=set().union(*(r['hit'] for r in take))
                gains=after[k]-before
                assert not hits.intersection(before)
                out=dict(arm=a,h=h,method=k,**count(take),verified_M=sum(r['y']=='M' for r in take) if a in labels else '',
                         queries=N,gross=len(gains),lost=len(before-after[k]),single=len(hits&gains),
                         blocked=len(hits-gains),multi=len(gains-hits),net=len(after[k])-len(before),
                         improvement=100*(len(after[k])-len(before))/N)
                outcomes.append(out)
        comparisons=[]
        if a=='raw':
            comparisons=[('E3','novel'),('E3','E1'),('E3','Pre')]
            if a in labels:comparisons+=[('E2','E3'),('E2','novel')]
            if synthetic:comparisons+=[('E4','E3'),('E5','E3'),('E5','E5R')]
            if controls:comparisons+=[('Unpriced','E3'),('MassRisk','Mass'),('Mass','Long')]
        if 'Prop' in methods:comparisons+=[('Prop','Absent'),('Prop','AtomExtra')]
        if 'E3A' in methods:comparisons+=[('E3A','AtomExtra'),('E2A','AtomExtra')]
        for l,r in comparisons:
            for metric in ['single','multi','net','opportunities','rate','improvement','auc','within','matched_cost']:
                if metric in ['auc','within','matched_cost']:
                    by={(u['h'],u['method']):u[metric] for u in roc_rows if u['arm']==a and u['scope']=='fits50' and u['score']=='rank' and u['target']=='hit'}
                else:by={(u['h'],u['method'].removesuffix('-50')):u[metric] for u in outcomes if u['arm']==a}
                diffs.append(dict(arm=a,left=l,right=r,metric=metric,**boot([by[h,l]-by[h,r] for h in HIST])))
        for label in ['all']+(['M'] if a in labels else []):
            g=[b for b in bounds if b['arm']==a and b['label']==label]
            bounds.append(dict(arm=a,h='pooled',label=label,**{
                k:(max if k=='max_local' else sum)(b[k] for b in g)
                for k in g[0] if k not in ('arm','h','label')}))
        if a in labels:
            for name in ['E3' if a=='raw' else 'E3A']:
                if name not in methods:continue
                for metric in ['auc','within','matched_cost']:
                    by={(u['h'],u['target']):u[metric] for u in roc_rows if u['arm']==a and u['scope']=='fits50' and u['score']=='pred' and u['method']==name}
                    diffs.append(dict(arm=a,left=name+' M',right=name+' hit',metric=metric,**boot([by[h,'M']-by[h,'hit'] for h in HIST])))
            by={(u['h'],u['label']):u['rate'] for u in labels_rows if u['arm']==a and u['scope']=='fits50'}
            if all(by[h,k]!='' for h in HIST for k in ('M','E')):
                diffs.append(dict(arm=a,left='M',right='E',metric='rate',**boot([by[h,'M']-by[h,'E'] for h in HIST])))
    for name,g in [('line_labels',labels_rows),('line_roc',roc_rows),('line_selections',outcomes),('line_pairs',diffs),('line_bound',bounds)]:export(name,g)
    for group in (labels_rows,roc_rows,outcomes):
        for r in group:
            if r['h']=='pooled' and (group!=roc_rows or r['scope']=='fits50' and r['score']=='rank'):print(r)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--teacher',nargs='+',default=[],choices=['raw','atom'])
    p.add_argument('--synthetic',action='store_true')
    p.add_argument('--controls',action='store_true')
    args=p.parse_args()
    run(args.teacher,args.synthetic,args.controls)
