"""Exact nonlinear bit price for unordered historical versions with their latest tuples.
Run from the study root with ./run checks/ranked.py. Only regenerate the input streams.
"""
from math import comb
import resource, time
from itertools import combinations
from lib9 import Path, read, group, table, means, np
from saturation import send, recv
from transfer import delta

def rank(choices):
    return sum(comb(j,i) for i,j in enumerate(sorted(choices),1))

def inverse(r,U,m):
    # Colex unranking. For long lists update a running binomial by exact recurrence.
    assert 0<=r<comb(U,m)
    if not m:return []
    out=[];x=U-1
    if m>=30:
        v=comb(x,m)
        while m:
            while v>r:
                v=v*(x-m)//x
                x-=1
            out.append(x);r-=v
            if m==1:break
            v=v*m//x
            m-=1;x-=1
    else:
        while m:
            lo,hi=m-1,x+1
            while hi>lo+1:
                mid=(lo+hi)//2
                if comb(mid,m)<=r:lo=mid
                else:hi=mid
            out.append(lo)
            r-=comb(lo,m);x=lo-1;m-=1
    assert r==0
    return out

def encode(d,latest,past):
    # Four-byte schema. C, the shared radix of all noncurrent set sizes, costs one byte.
    U=d**4;n=len(latest);C=max(map(len,past))
    head=bytes([8,n,d,C-1])
    assert 1<=C<=256 and len(past)==n
    payload=0;cap=1
    for a,h in zip(latest,past):
        assert a in h
        m=len(h)-1
        radix=comb(U-1,m)
        payload=payload*radix+rank(v-(v>a) for v in h if v!=a)
        cap*=radix
    for a,h in zip(latest,past):
        payload=(payload*U+a)*C+len(h)-1
        cap*=U*C
    assert 0<=payload<cap
    return send(head+payload.to_bytes(((cap-1).bit_length()+7)//8,'little'))

def decode(packet):
    data=recv(packet)
    codec,n,d,minus_one=data[:4]
    assert codec==8
    U=d**4;C=minus_one+1
    payload=int.from_bytes(data[4:],'little')
    latest=[None]*n;sizes=[None]*n;past=[None]*n
    for i in reversed(range(n)):
        payload,sizes[i]=divmod(payload,C)
        payload,latest[i]=divmod(payload,U)
    for i in reversed(range(n)):
        m=sizes[i];a=latest[i]
        payload,r=divmod(payload,comb(U-1,m))
        past[i]={a}|{v+(v>=a) for v in inverse(r,U-1,m)}
    assert not payload
    return d,latest,past

def stream(seed,n,d,mode):
    rng=np.random.default_rng(seed)
    V=rng.integers(0,d,(2048,4))
    if mode=='local':
        for i in range(n,len(V)):
            j=rng.integers(4);w=V[i,j];V[i]=V[i-n];V[i,j]=w
    return list(map(int,V@(d**np.arange(4))))

def run():
    start=time.process_time()
    for U in range(1,10):
        for m in range(U+1):
            for h in combinations(range(U),m):
                assert sorted(inverse(rank(h),U,m))==list(h)
    out=[];checks=0;cases=0
    for split in ['collision','transfer']:
        R=[]
        for f in sorted((Path('results')/split).glob('*.json.gz')):
            for (s,n,d,mode),trials in group(read(f),'seed n d mode').items():
                E=stream(s,n,d,mode);V=np.array(E)[:,None]//(d**np.arange(4))%d;latest=[None]*n;past=[set() for _ in range(n)];prev=0
                for (t,),sub in sorted(group(trials,'t').items()):
                    # Only a prior decoded state and new items are used to update.
                    for j in range(prev,t):
                        latest[j%n]=E[j];past[j%n].add(E[j])
                    pkt=encode(d,latest,past)
                    result=decode(pkt);assert result==(d,latest,past)
                    assert latest==E[t-n:t] and past==[set(E[j:t:n]) for j in range(n)]
                    _,latest,past=result
                    checks+=1;prev=t
                    delta_len = delta(n,d,V[:t])
                    assert sorted(r['k'] for r in sub)==[1,2,3]
                    for x in sub:
                        assert delta_len==x.get('delta',delta_len)
                        pre=min(x['alternative'],x.get('delta',10**8))
                        best=min(len(pkt),pre)
                        R.append(dict(n=n,d=d,mode=mode,k=x['k'],t=t,act=x['act'],usable=x['usable'],
                                      rank=len(pkt),prior=pre,best_alt=best,saving=best-x['act'],
                                      delta=delta_len,saving_with_delta=min(delta_len,best)-x['act'],
                                      **{f:x[f] for f in ['owners','dense','sparse','ordered']}))
        for ix,trials in group(R,'n d mode k t').items():
            assert len(trials)==10
            fixed=min(means(trials,'rank delta owners dense sparse ordered').values())
            out.append(dict(split=split,fixed_alt=fixed,**dict(zip('n d mode k t'.split(),ix)),
                            **means(trials,'act usable rank prior best_alt saving delta saving_with_delta')))
        cases+=len(R)
        W=[x for x in out if x['split']==split and x['saving']>0]
        print(split,'winning cells',len(W),'max actionable fraction',max(x['usable'] for x in W),
              'winners at >=25%',sum(x['usable']>=.25 for x in W),
              'winners at >=50%',sum(x['usable']>=.5 for x in W))
        print('largest usable among winners',max(W,key=lambda x:x['usable']))
        for label in ['fixed','per_instance']:
            A=[x for x in out if x['split']==split and (x['saving_with_delta']>0 if label=='per_instance' else x['fixed_alt']>x['act'])]
            print('adding delta unconditionally',label,len(A),'max usable',max(x['usable'] for x in A))
    assert checks==1280 and cases==3840 and len(out)==384
    table('results/ranked.csv',out)
    print(checks,'round trips,',cases,'seed-width measurements,',len(out),'condition means')
    print('CPU seconds',time.process_time()-start,'peak Linux KiB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
if __name__=='__main__':run()
