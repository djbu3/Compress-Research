"""Chronological replay with isolated policy calls and cached source-side inferences."""
from worlds import *
from decisions import start,step,retrieve,materialize,action,cell
import resource,sys
ARMS='always raw factor both defer map packed wait1 wait2 wait3 confidence channel conflict simple error learn3 learn9 learn18'.split()
METRICS='initial exact paths any_support correct_graph path48 path96 b0 z0 tok0 bfinal zfinal tokfinal avgbytes zavg avgtokens ms_write us_query changes rescued harmed selected'
REGIMES='base named silent certain flip bad clean'.split()
def fit():
    ds=[]
    for seed in range(80):
        w=synthetic(8000+seed)
        for o,d in zip(w.initial,outcomes(w),strict=True):
            ds.append(dict(seed=seed,cell=cell(o),**d))
    # Table-based policy learning from development feedback only
    learn={k:[1-avg(r['initial'] for r in a),avg(r['gain'] for r in a)] for (k,),a in group(ds,'cell').items()}
    assert len(learn)==8
    table('results/training.csv',ds)
    dump('results/policy.json',learn)
    return learn
def paths(w):
    targets=[]
    for a,roles in w.questions:
        p=[]
        for role in roles:
            z,=[x for x in w.truth if x[0]==a and x[2]==role];p.append(z);a=z[1]
        targets.append(p)
    return targets
def play(w,key,learner,detail=False,price=True):
    timing=0;states=[];changed=0
    for t,packets in enumerate((None,*w.packets)):
        tt=now()
        b=start(w.initial,key,learner) if t==0 else step(prev,key,t,packets)
        timing+=now()-tt
        if t:changed+=int(prev!=b)
        states.append(b);prev=b
    base=materialize(states[0]);y=materialize(b)
    raw0=[int(a==g) for a,g in zip(base,w.truth,strict=True)]
    raw1=[int(a==g) for a,g in zip(y,w.truth,strict=True)]
    targets=paths(w)
    tt=now()
    selected=retrieve(b,w.questions)
    query=(now()-tt)*1e6/max(1,len(w.questions))
    pool=set(y)
    support=[all(x in pool for x in p) for p in targets]
    got=[v==p for v,p in zip(selected,targets,strict=True)]
    assert all(a<=h for a,h in zip(got,support))
    pprices=[cost(enc(p)) for p in selected] if price else [0]*len(selected)
    sizes=[len(r) for r in states];z=[len(zlib.compress(r,6)) for r in states]
    tok=[cost(r) for r in states] if price else [0]*5
    d=dict(initial=avg(raw0),exact=avg(raw1),paths=avg(got),any_support=avg(support),
           correct_graph=int(all(raw1)),path48=avg(u and t<=48 for u,t in zip(got,pprices)),
           path96=avg(u and t<=96 for u,t in zip(got,pprices)),b0=sizes[0],z0=z[0],tok0=tok[0],
           bfinal=sizes[-1],zfinal=z[-1],tokfinal=tok[-1],avgbytes=avg(sizes[:4]),zavg=avg(z[:4]),
           avgtokens=avg(tok[:4]),ms_write=1000*timing,us_query=query,changes=changed,
           rescued=avg(v>u for u,v in zip(raw0,raw1)),harmed=avg(v<u for u,v in zip(raw0,raw1)),
           selected=avg(action(key,o,learner)!='plain' for o in w.initial))
    if detail:d.update(trace=dict(states=[b.decode() for b in states],raw0=raw0,raw1=raw1,targets=targets,selected=selected))
    return d
def sweep(regime,L,n=64,offset=9000):
    t=now();runs=[];diag=[];traces=[]
    for i in range(n):
        seed=offset+i;w=synthetic(seed,regime)
        trial={}
        for o,x in zip(w.initial,outcomes(w)):
            diag.append(dict(regime=regime,seed=seed,cell=cell(o),pred_err=L[cell(o)][0],pred_gain=L[cell(o)][1],**x))
        keys=ARMS.copy();Random(44+i).shuffle(keys)
        for key in keys:
            d=play(w,key,L,detail=i<2)
            if i<2:traces.append(dict(seed=seed,policy=key,**d.pop('trace')))
            runs.append(dict(regime=regime,seed=seed,policy=key,**d))
            trial[key]=d
        for k in ('raw','both','factor','defer','packed'):
            for m in ('exact','paths','harmed','rescued'):
                assert trial[k][m]==trial['map'][m]
        if regime in ('named','silent'):assert trial['map']['exact']==trial['always']['exact']
        if regime=='bad' or regime=='base':assert trial['map']['paths']==trial['map']['any_support']
    print(regime,n,'worlds',len(runs),'timed',round(now()-t,3),'s',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
    return dict(rows=runs,diag=diag,traces=traces)
def summarize():
    agg=[];pairs=[];cal=[];cells=[];ds=[];signal=[]
    for view in REGIMES:
        saved=read(f'results/sim_{view}.json.gz')
        runs=saved['rows'];ds+=runs;b=saved['diag']
        def forkey(key):return sorted([r for r in runs if r['policy']==key],key=lambda r:r['seed'])
        for k in ARMS:
            group0=forkey(k)
            agg.append(dict(regime=view,policy=k,**means(group0,METRICS)))
            for ref in ['always','confidence','simple','map']:
                ref0=forkey(ref)
                for m in ['exact','paths','avgbytes','zavg','avgtokens']:
                    pairs.append(dict(regime=view,policy=k,ref=ref,metric=m,**interval([u[m]-v[m] for u,v in zip(group0,ref0)])))
        for target in ['error','rescue']:
            for sig in ['conf','disagree','track','pred_err','pred_gain']:
                x=[1-d[sig] if sig=='conf' else d[sig] for d in b]
                y=[int(not d['initial']) if target=='error' else int(d['gain']>0) for d in b]
                cal.append(dict(regime=view,forecast=sig,target=target,**reliability(np.clip(x,0,1),y)))
        for k,z in group(b,'track conf').items():
            cells.append(dict(regime=view,track=k[0],conf=k[1],n=len(z),**means(z,'initial later received gain pred_gain')))
        for k,z in group(b,'cell').items():
            signal.append(dict(regime=view,cell=k[0],n=len(z),**means(z,'initial later received gain pred_gain')))
    for f,a in [('worlds',ds),('sim',agg),('pairs',pairs),('risk',cal),('cells',cells),('signal',signal)]:table('results/'+f+'.csv',a)
if __name__=='__main__':
    if sys.argv[1]=='smoke':
        L=fit();sweep('base',L,4,7000)
    else:
        L=read('results/policy.json')
        for view in REGIMES:
            file=f'results/sim_{view}.json.gz'
            if not Path(file).exists():dump(file,sweep(view,L))
        summarize()
