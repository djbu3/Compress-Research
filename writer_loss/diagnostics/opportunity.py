"""Offline per-question feasibility from complete, previously audited witnesses.
Never callable by a writer. No selected lines or evidence links leave this process.
"""
import itertools
from diagnose import (read,load,export,group,fraction,ROOT,D,HIST,FINAL,memory,gzip,json,defaultdict,Counter,grade,replay,np)
RATIOS=(.25,.5,.85,None)
def minimal(options):
    out=[]
    for choice in sorted(set(options),key=lambda v:(len(v),tuple(sorted(v)))):
        if not any(prior<=choice for prior in out):out.append(choice)
    return out
def sets(h,a):
    seq=read(D/f'sources/conv-{h}.json')
    texts=[];session={};charge={};parent=[];multimap=defaultdict(list);base=[]
    for j,s in enumerate(seq):
        def generated(name):return memory.generated(s,read(D/f'writers2/{name}/conv-{h}/{j+1:03}.json'))
        e=generated('event')
        base.append(memory.tokens(memory.pack(e)))
        block=memory.raw_session(s) if a=='raw' else generated(a)
        for t in block:
            line=len(session);session[line]=j;charge[line]=memory.tokens(memory.DATE.match(t)[2]+'\n')
            for p in memory.split(t):
                multimap[p].append(len(texts));texts.append(p);parent.append(line)
        assert base[-1]+sum(charge[i] for i in session if session[i]==j)==memory.tokens(memory.pack(e+block))
    assert texts==read(D/f'snap/{h}/{a}_all.json')['records']
    if a=='raw':
        origin=read(D/f'snap/{h}/raw.json')
        with gzip.open(D/f'frozen/scores/review/conv-{h}.jsonl.gz','rt') as f:
            ev=next(v for v in map(json.loads,f) if v['key']==origin['source_key'])['evidence']
    else:ev=read(D/f'review/{h}/atom_all.json')
    def options(groups):
        return minimal(frozenset(parent[j] for j in match) for g in groups
                       for match in itertools.product(*(multimap[texts[i-1]] for i in sorted(g)))
                       if all(x<y for x,y in zip(match,match[1:])))
    return {int(i):[options(g) for g in both] for i,both in ev.items()},session,charge,base

def oracle(paths,events,side,session,charge,base):
    feasible=[]
    for p in paths:
        route=p['atoms']
        if any(events[i][1]<=FINAL for i in route):continue
        needs=[i for i in route if events[i][0]>FINAL]
        if not needs:return [frozenset()]
        causes=[side.get(i,([],[]))[0] for i in needs]
        if any(not c for c in causes):continue
        toxic=[group for i in route for group in side.get(i,([],[]))[1]]
        options=[frozenset()]
        for c in sorted(causes,key=len):
            options=minimal(o|g for o in options for g in c if not any(b <= o|g for b in toxic))
        feasible+=options
    return minimal(feasible)
def metrics(options,session,cost,base,ratio):
    feasible=[]
    for o in options:
        due=Counter()
        for i in o:due[session[i]]+=cost[i]
        if ratio is None or all(v<=int(base[j]*ratio) for j,v in due.items()):feasible.append((len(o),sum(due.values())))
    return dict(possible=int(bool(feasible)),one=int(any(n==1 for n,c in feasible)),two=int(any(n==2 for n,c in feasible) and all(n>=2 for n,c in feasible)),
                min_lines=min((n for n,c in feasible),default=''),min_cost=min((c for n,c in feasible),default=''))

def test():
    # Jointly required lines can serve multiple atoms, while a negative witness can invalidate both.
    f=frozenset
    z=FINAL+1;paths=[dict(first=1,atoms=[0,1])];event={i:(z,z) for i in (0,1)}
    side={0:[[f([0]),f([2])],[f([0,1])]],1:[[f([1]),f([2])],[]]}
    session={0:0,1:0,2:1};bill={0:3,1:4,2:5};base=[19,9]
    a=oracle(paths,event,side,session,bill,base)
    assert a==[f([2])] and not metrics(a,session,bill,base,.5)['possible']
    assert metrics(a,session,bill,base,.85)['possible']
    event[0]=(1,2);assert not oracle(paths,event,side,session,bill,base)
    # Exhaustive independent test for 80 signed multi-route problems.
    import random
    rng=random.Random(9237)
    for _ in range(80):
        n=7;session={i:rng.randrange(3) for i in range(n)};cost={i:rng.randint(1,11) for i in range(n)};base=[15,20,30]
        I=range(4);paths=[dict(first=1,atoms=[0,1,2]),dict(first=1,atoms=[2,3])]
        event={i:(rng.choice([z,z,1]),rng.choice([z,z,z,z,2])) for i in I}
        g=lambda:f(rng.sample(range(n),rng.randint(1,3)))
        side={i:([g() for _ in range(rng.randrange(5))],[g() for _ in range(rng.randrange(2))]) for i in I}
        possible=oracle(paths,event,side,session,cost,base)
        all_valid=[]
        for mask in range(2**n):
            take=f(i for i in range(n) if mask>>i&1)
            marks={i:tuple(1 if event[i][j]<=FINAL or any(x<=take for x in side[i][j]) else z for j in [0,1]) for i in I}
            if grade(paths,marks)[0]=='E':all_valid.append(take)
        assert possible==minimal(all_valid)
        for r in RATIOS:
            m=metrics(possible,session,cost,base,r);exact=metrics(all_valid,session,cost,base,r)
            assert all(m[key]==exact[key] for key in ['min_lines','possible','min_cost'])
    print('Signed conflict controls and 80 enumerated settings passed')
def run():
    test();trace=[];writer=[]
    observed={(r['h'],int(r['q'])):r for r in load(ROOT/'questions.csv')}
    for h in HIST:
        P=read(D/f'frozen/audit/sets/conv-{h}.json')['panel'];events,k=replay(h,'event')
        for s in range(1,k+1):
            for a in ['event','atom']:
                r=read(D/f'writers2/{a}/conv-{h}/{s:03}.json')
                writer.append(dict(h=h,step=s,arm=a,reason=r['reason'],inputs=r['inputs'],outputs=r['outputs']))
        for a in ['atom','raw']:
            side,session,cost,base=sets(h,a)
            for q in P:
                if q['kind']!='positive':continue
                info=observed[h,q['qid']]
                if int(info['event']):continue
                paths=q['paths'];marks={i:events.get(i,(FINAL+1,FINAL+1)) for route in paths for i in route['atoms']}
                options=oracle(paths,marks,side,session,cost,base)
                assert bool(options)>=bool(int(info['event_plus_'+a]))
                if a=='atom':assert bool(options)<=bool(int(info['upper']))
                for r in RATIOS:
                    result=metrics(options,session,cost,base,r)
                    trace.append(dict(h=h,q=q['qid'],arm=a,ratio=r or 'unlimited',event=info['state'][0],min_width=info['min_width'],**result))
    export('oracle',trace);export('generation',writer);out=[]
    for a in ['atom','raw']:
        for ratio in RATIOS:
            g=[r for r in trace if r['arm']==a and r['ratio']==(ratio or 'unlimited')]
            y=[]
            for h,v in group(g).items():
                rows=[r for (k,q),r in observed.items() if k==h]
                y.append(sum(r['possible'] for r in v)/len(rows)*100)
            inc=np.array(y);assert len(inc)==7
            b=np.random.default_rng(9101).choice(inc,(20000,len(inc)),replace=True).mean(axis=1)
            total=sum(x['possible'] for x in g);costs=[x['min_cost'] for x in g if x['possible']]
            out.append(dict(arm=a,ratio=ratio or 'unlimited',failed=len(g),repairable=total,one=sum(x['one'] for x in g),two=sum(x['two'] for x in g),
                            pooled_rate=100*total/len(g),median_min_tokens=np.median(costs),delta=inc.mean(),lo=np.percentile(b,2.5),hi=np.percentile(b,97.5),
                            oracle=fraction(list(observed.values()),'event')+inc.mean()))
    export('opportunity',out)
    print('Question-conditional bounds computed from archived witnesses only')
if __name__=='__main__':run()
