"""Held-out finite worlds. No fitted parameters. Additional bit-exact delta baseline."""
from saturation import *
def avoid(n,d,k,end):
    # per-plan Hamming chain with the all-match state killed
    w=np.arange(1,k+1)
    p=np.array([comb(k,r)*(d-1)**r/d**k for r in w])
    a=w/(4*d);b=(k-w)*(d-1)/(4*d)
    T=np.diag(1-a-b)+np.diag(a[1:],-1)+np.diag(b[:-1],1)
    return float((p@np.linalg.matrix_power(T,end//n-1)).sum()**(n-1))
def delta(n,d,v):
    # special code d*4 for escape, repeat uses field zero. Decoder uses only encoded bits.
    changed=v[n:]!=v[:-n];axis=changed.argmax(1)
    codes=axis*d+v[n:][np.arange(len(axis)),axis];codes[changed.sum(1)>1]=4*d
    frames=np.concatenate((v[:n],v[n:][codes==4*d]))@(d**np.arange(4))
    pkt=send(bytes([7,n,d])+len(v).to_bytes(2,'little')+pack(codes,d*4+1)+pack(frames,d**4))
    b=recv(pkt);N=int.from_bytes(b[3:5],'little')-n
    x=unpack(b[5:],4*d+1,N);L=5+(bits(4*d+1)*N+7)//8
    f=unpack(b[L:],d**4,n+int((x==d*4).sum()))
    out=np.empty((N+n,4),dtype=np.int64)
    T=f[:,None]//(d**np.arange(4))%d
    out[:n]=T[:n];j=n
    for i,t in enumerate(x,n):
        if t==4*d:out[i]=T[j];j+=1
        else:out[i]=out[i-n];out[i,t//d]=t%d
    assert np.array_equal(out,v)
    return len(pkt)
def extension(seed,n,d,mode,R):
    rng=np.random.default_rng(seed);V=rng.integers(0,d,(2048,4))
    if mode=='local':
        for i in range(n,len(V)):
            j=rng.integers(4);w=V[i,j];V[i]=V[i-n];V[i,j]=w
    masks=list(combinations(range(4),3))
    refs=[tuple(i for i,m in enumerate(masks) if set(pair)<=set(m)) for pair in combinations(range(4),2)]
    Q=V[:,np.array(masks)]@(d**np.arange(3))+np.arange(4)*d**3
    for (end,),rows1 in group(R,'t').items():
        o=np.zeros((4*d**3,n),np.uint8);o[Q[:end],(np.arange(end)%n)[:,None]]=1
        rescue=(o.sum(1)[Q[:end]]==1)[:,refs]
        b=delta(n,d,V[:end])
        for x in rows1:
            y=x['predicted'] if mode=='iid' else avoid(n,d,x['k'],end)
            x.update(estimate=y,abs_error=abs(y-x['usable']),iid_error=abs(x['predicted']-x['usable']),delta=b,
                     effective_save=min(b,x['alternative'])-x['act'])
            if x['k']==2:x.update(third=float(rescue.mean()),best=float(rescue.any(2).mean()),both=float(rescue.all(2).mean()))
            if x['k']==3:assert abs(rescue.mean()-x['usable'])<1e-10
    return R
if __name__=='__main__':
    folder=Path('results/transfer');folder.mkdir(exist_ok=True)
    output=[]
    for n in (8,16):
        for d in (5,9):
            for mode in ['iid','local']:
                z=folder/f'{n}_{d}_{mode}.json.gz'
                if not z.exists():
                    t=now()
                    dump(z,[x for seed in range(36110,36120) for x in extension(seed,n,d,mode,study(seed,n,d,mode))])
                    print(z,round(now()-t,3),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
                output.extend(read(z))
    ix='n d mode k t'
    A=[dict(zip(ix.split(),i),**means(x,'act ordered delta owners alternative effective_save single slots shared unseen usable predicted estimate abs_error iid_error third best both')) for i,x in group(output,ix).items()]
    table(folder/'means.csv',A)
    print('early win',sum(x['effective_save']>0 and x['usable']>=.5 for x in A),sum(x['effective_save']>0 for x in A),len(A))
    for i,x in group(A,'mode').items():
        print(i,means(x,'abs_error iid_error'),max(x['usable'] for x in x if x['effective_save']>0))
