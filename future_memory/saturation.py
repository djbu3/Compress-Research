"""Finite-address action only. Universe sizes and order are part of the protocol.
Each typed value is an integer. Packet [codec, n, D, k, ...] plus compression flag."""
from lib9 import *
from itertools import combinations
from math import comb
import resource
def bits(n):return (n-1).bit_length()
def pack(x,n):
    a=np.asarray(x,dtype=np.uint32).reshape(-1,1)
    return np.packbits(((a>>np.arange(bits(n)))&1).astype(np.uint8)).tobytes()
def unpack(b,n,count):
    a=np.unpackbits(np.frombuffer(b,dtype=np.uint8))[:count*bits(n)].reshape(-1,bits(n))
    return a@(1<<np.arange(bits(n)))
def send(x):
    z=zlib.compress(x,9)
    return b'z'+z if len(z)<len(x) else b'p'+x
def recv(z):return zlib.decompress(z[1:]) if z[:1]==b'z' else z[1:]
def decode(z):
    x=recv(z);codec,n,d,k=x[:4];L=comb(4,k)*d**k
    t=(bits(d**4)*n+7)//8
    cur=unpack(x[4:],d**4,n);b=x[4+t:]
    if codec==1:body=unpack(b,n+2,L)
    if codec==2:body=unpack(b,2,L*n).reshape(L,n)
    if codec==3:body=unpack(b,2,n*d**4).reshape(n,-1)
    if codec==4:
        size=np.frombuffer(b[:2*n],'<u2')
        body=np.split(unpack(b[2*n:],d**4,int(size.sum())),np.cumsum(size)[:-1])
    if codec==5:body=unpack(b[2:],d**4,int.from_bytes(b[:2],'little'))
    return cur,body
def shrink(a):
    return np.where(a.sum(1)>1,a.shape[1]+1,(a.sum(1)==1)*(1+a.argmax(1)))
def study(seed,n,d,mode):
    rng=np.random.default_rng(seed)
    V=rng.integers(0,d,(2048,4))
    if mode=='local':
        for i in range(n,len(V)):
            j=rng.integers(4);w=V[i,j];V[i]=V[i-n];V[i,j]=w
    events=V@(d**np.arange(4))
    results=[];cutoffs=[16,32,64,128,256,512,1024,2048]
    # Uniform round-robin updates. Current array and prior observations only.
    for k in [1,2,3]:
        M=np.array(list(combinations(range(4),k)))
        Q=V[:,M]@(d**np.arange(k))+np.arange(len(M))*d**k
        L=len(M)*d**k;h=np.zeros(L,dtype=np.uint8)
        owners=np.zeros((L,n),dtype=np.uint8)
        current=np.zeros(n,dtype=int);full=np.zeros((n,d**4),dtype=np.uint8)
        s=0
        for end in cutoffs:
            tick=now()
            for i in range(s,end):
                keys=Q[i];u=i%n;old=h[keys]
                h[keys]=np.where((old==0)|(old==u+1),u+1,n+1)
                current[u]=events[i]
            elapsed=now()-tick
            owners[Q[s:end],(np.arange(s,end)%n)[:,None]]=1
            full[np.arange(s,end)%n,events[s:end]]=1
            assert np.array_equal(h,shrink(owners))
            cur=pack(current,d**4)
            def serial(c,b):
                pkt=bytes([c,n,d,k])+cur+b
                z=send(pkt)
                return z,len(pkt)
            a,raw=serial(1,pack(h,n+2));b,_=serial(2,pack(owners,2))
            c,_=serial(3,pack(full,2))
            e,_=serial(4,full.sum(1).astype('<u2').tobytes()+pack(np.where(full)[1],d**4))
            f,_=serial(5,end.to_bytes(2,'little')+pack(events[:end],d**4))
            # ordered control includes latest twice. Also compute compact cost with latest implicit.
            opt=send(bytes([6,n,d,k])+end.to_bytes(2,'little')+pack(events[:end],d**4))
            assert np.array_equal(unpack(recv(opt)[6:],d**4,end),events[:end])
            assert np.array_equal(decode(a)[0],current)
            h=decode(a)[1].astype(np.uint8);current=decode(a)[0]
            assert np.array_equal(h,shrink(decode(b)[1]))
            assert np.array_equal(decode(c)[1],full)
            assert all(np.array_equal(r,np.flatnonzero(t)) for r,t in zip(decode(e)[1],full))
            assert np.array_equal(decode(f)[1],events[:end])
            # exhaustive valid amendment check for every distinct reference to a unique plan
            sing=np.where((h>0)&(h<=n))[0]
            assert np.array_equal(h[sing]-1,owners[sing].argmax(1))
            oldstates=h[Q[:end]]
            results.append(dict(seed=seed,n=n,d=d,mode=mode,k=k,t=end,
                act=len(a),raw=raw,owners=len(b),dense=len(c),sparse=len(e),ordered=len(opt),
                alternative=min(map(len,(b,c,e,opt))),save=min(map(len,(b,c,e,opt)))-len(a),
                single=len(sing),slots=L,shared=int((h>n).sum()),unseen=int((h==0).sum()),
                usable=float((oldstates<=n).mean()),predicted=(1-1/d**k)**(end-end//n),
                us=elapsed*1e6/(end-s)))
            s=end
    return results
if __name__=='__main__':
    folder=Path('results/collision');folder.mkdir(exist_ok=True)
    allrows=[]
    for n in (8,16):
        for d in (3,7):
            for mode in ['iid','local']:
                z=folder/f'{n}_{d}_{mode}.json.gz'
                if not z.exists():
                    t=now()
                    dump(z,[x for seed in range(10) for x in study(302010+seed,n,d,mode)])
                    print(z,round(now()-t,3),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
                allrows.extend(read(z))
    table(folder/'means.csv',[dict(zip(['n','d','mode','k','t'],ix),**means(x,'act raw owners dense sparse ordered alternative save single slots shared unseen usable predicted us')) for ix,x in group(allrows,'n d mode k t').items()])
