from simulate import *
from decisions import *
import hashlib
def forks(seed,regime):
    # Generate the undirected skeleton and independent directions before observations.
    g=Random(seed);pool=g.sample([f'U{i:03}' for i in range(200)],30)
    f=[];requests=[]
    for root in [0,15]:
        roles=g.sample(['guide','parent','partner'],3)
        requests.append((pool[root],roles))
        for k in range(7):
            j=pool[root+k];bs=g.randrange(2)
            for i in range(2):
                child=pool[root+2*k+1+i];u,v=(j,child) if i==bs else (child,j)
                f.append((u,v,roles[(k+1).bit_length()-1],g.randrange(2),g.randrange(3)))
    return transmit(g,f,requests,regime)
def constrained(blob,requests,blind):
    fs=materialize(blob)
    pths=[]
    for node,rs in requests:
        pth=[]
        for r in rs:
            opts=[]
            for a,b,k,t,s in fs:
                if node not in (a,b) or k!=r:continue
                other=b if a==node else a
                opts.append((not blind and a!=node,other,t,s))
            assert len(opts)==2
            _,b,t,s=min(opts)
            pth.append((node,b,r,t,s));node=b
        pths.append(pth)
    return pths
def panel(view):
    L=read('results/policy.json')
    res=[];log=[];starttime=now()
    for i in range(128):
        seed=i+24000
        w=forks(seed,view);tgt=paths(w);blind0=None
        keys=ARMS.copy();Random(seed+9).shuffle(keys)
        for k in keys:
            d=play(w,k,L,detail=True,price=False);h=d.pop('trace')
            del d['tok0'],d['tokfinal'],d['avgtokens'],d['path48'],d['path96']
            b=h['states'][-1].encode()
            t=now();sol=constrained(b,w.questions,False)
            d['structured_us']=(now()-t)*1e6/2
            blind=constrained(b,w.questions,True)
            if blind0 is not None:assert blind==blind0
            blind0=blind
            d['blind']=avg(a==b for a,b in zip(blind,tgt))
            d['forced']=avg(a==b for a,b in zip(sol,tgt))
            res.append(dict(regime=view,seed=seed,policy=k,**d))
            if i==0:log.append(dict(policy=k,trace=h,forced=sol,blind=blind))
    print(view,len(res),now()-starttime,'s',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    return dict(rows=res,traces=log)
def main():
    # earlier 448 graph families and trajectories must be identical after extracting transmit()
    for r in REGIMES:
        d=read('results/sim_'+r+'.json.gz')
        for seed in range(9000,9064):
            cut=(seed-9000)*24
            assert all(all(x[k]==v for k,v in z.items()) for x,z in zip(d['diag'][cut:cut+24],outcomes(synthetic(seed,r)),strict=True))
    allrows=[];agg=[];paired=[]
    for view in ['base','named','bad']:
        f=Path(f'results/forks_{view}.json.gz')
        if not f.exists():dump(f,panel(view))
        rr=read(f)['rows'];allrows+=rr
        byk={k:[r for r in rr if r['policy']==k] for k in ARMS}
        for k,data in byk.items():
            agg.append(dict(regime=view,policy=k,**means(data,' '.join(list(data[0])[3:]))))
            for ref in ('always','map'):
                for metric in ('exact','paths','forced'):
                    paired.append(dict(regime=view,policy=k,ref=ref,metric=metric,**interval([x[metric]-y[metric] for x,y in zip(data,byk[ref])])))
    table('results/forks.csv',agg);table('results/fork_worlds.csv',allrows);table('results/fork_paired.csv',paired)
if __name__=='__main__':main()
