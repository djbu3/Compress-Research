"""Exercise live edits after compact state serialization. Compare to full typed history."""
from transfer import *
import itertools
def keys(v,M,d):
    return v[M]@(d**np.arange(M.shape[1]))+np.arange(len(M))*d**M.shape[1]
def append(h,q,i,n):
    x=h[q];h[q]=np.where((x==0)|(x==i+1),i+1,n+1)
def packet(n,d,k,current,h):
    return send(bytes([1,n,d,k])+pack(current@(d**np.arange(4)),d**4)+pack(h,n+2))
def update(b,q,j,x):
    _,n,d,k=recv(b)[:4]
    raw,h=decode(b)
    current=raw[:,None]//(d**np.arange(4))%d
    found=int(h[q]);idx=found-1 if 1<=found<=n else -1
    if idx>=0:
        current[idx,j]=x
        append(h,keys(current[idx],np.array(list(combinations(range(4),k))),d),idx,n)
    return idx,packet(n,d,k,current,h)
def experiment(seed,n,d,k):
    R=np.random.default_rng(seed)
    H=[[v] for v in R.integers(d,size=(n,4))]
    M=np.array(list(combinations(range(4),k)))
    def gold():
        a=np.zeros((len(M)*d**k,n),np.uint8)
        for i,S in enumerate(H):
            for v in S:a[keys(v,M,d),i]=1
        return a
    current=np.array([s[-1] for s in H])
    b=packet(n,d,k,current,shrink(gold()))
    A=[]
    for step in range(64):
        # Even turns can be unsupported. Others refer by a historical combination.
        if step%2:q=int(R.integers(len(M)*d**k))
        else:q=int(R.choice(keys(R.choice(H[R.integers(n)]),M,d)))
        j=int(R.integers(4));x=int(R.integers(d))
        I=np.where(gold()[q])[0]
        t=now();idx,b=update(b,q,j,x);elapsed=1e6*(now()-t)
        assert idx==(I[0] if len(I)==1 else -1)
        if idx>=0:
            v=H[idx][-1].copy();v[j]=x;H[idx].append(v)
        raw,h=decode(b)
        assert np.array_equal(raw,np.array([s[-1] for s in H])@(d**np.arange(4)))
        assert np.array_equal(h,shrink(gold()))
        A.append((len(I),idx,elapsed))
    return dict(seed=seed,n=n,d=d,k=k,edits=64,unique=sum(x[0]==1 for x in A),
                empty=sum(x[0]==0 for x in A),ambiguous=sum(x[0]>1 for x in A),
                us=avg(x[2] for x in A),final_bytes=len(b))
def controls():
    # Same saturation before deletion of owner 0. Afterwards singleton owner differs.
    X=[{0,1},{0,2}]
    sig=lambda s:0 if not s else next(iter(s))+1 if len(s)==1 else 4
    assert sig(X[0])==sig(X[1]) and sig(X[0]-{0})!=sig(X[1]-{0})
    # Two alternate bindings, both unary owner maps saturated, pair owner differs.
    for a in range(2):
        u=np.zeros(4);p=np.zeros(4)
        for i in [0,1]:
            for x in [0,1]:
                y=x^i^a
                append(u,[x,2+y],i,2);append(p,[x*2+y],i,2)
        assert (u==3).all() and p[0]==1+a
    # Finite check of the Markov expression against enumeration for two independent plans,
    # one competing trajectory of length two, including repeated values.
    for k in range(1,4):
        outcomes=[]
        for v in itertools.product([0,1],repeat=4):
            for j,x in itertools.product(range(4),range(2)):
                w=list(v);w[j]=x
                outcomes.append(any(v[:k]) and any(w[:k]))
        assert abs(avg(outcomes)-avoid(2,2,k,4))<1e-12
if __name__=='__main__':
    s=now();controls()
    records=[experiment(91230+i,n,d,k) for n in (8,16) for d in (3,9) for k in (1,2,3) for i in range(3)]
    table('results/actions.csv',records)
    print('all edit and retraction checks passed', {k:sum(r[k] for r in records) for k in ['edits','unique','empty','ambiguous']},'mean us',avg(x['us'] for x in records),'wall',now()-s)
