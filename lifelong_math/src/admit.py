"""Only serialized prior state and current dated report records. No retrieval or reference dependency."""
from common import *
from memory import tokens,pack,unpack,date,DATE,plain
from store import features,choose
from functools import lru_cache
@lru_cache(20000)
def price(l):
    u,f,n=features(l)
    return f*(1+len(u))**.45/(n+7)**.88
@lru_cache(20000)
def benefit(l):return price(l)*(features(l)[-1]+7)
def jacc(a,b):
    u,v=features(a)[0],features(b)[0]
    return len(u&v)/max(1,len(u|v))
@lru_cache(20000)
def body(l):
    m=DATE.match(l)
    if not m or not m[2].startswith(' '):raise ValueError(l)
    s=m[2][1:]
    full=('!' if s.startswith(('!','@',' ',"'")) else '')+s
    a=re.match(r"^([a-zA-Z]{2,})([ '].*)$",s)
    return (full,a[1],a[2]) if a and tokens(a[2]+'\n')<tokens(full+'\n') else (full,None,None)
def prefix(lines):
    out=[];d='';last=''
    for l in lines:
        if d!=date(l):d=date(l);out.append('@'+d);last=None
        full,k,w=body(l)
        out.append(w if k and k==last else full)
        last=k
    return plain(out)
def restore(s):
    out=[];d='';last=None
    for t in s.splitlines():
        if t.startswith('@'):d=t[1:];last=None;continue
        if t.startswith((' ',"'")):r=last+t
        else:r=t[1:] if t.startswith('!') else t
        line=d+' '+r;out.append(line)
        last=body(line)[1]
    return out
def neighbors(L):return [i>0 and date(l)==date(L[i-1]) for i,l in enumerate(L)]
def dp(L,C,mode):
    """Exact node/edge objective with fixed charges for contiguous dates. No fractional coefficients for tokens."""
    n=len(L);neg=-1e20;base=np.full(C+1,neg);base[0]=0.
    arcs=[];same=neighbors(L);ranges=[];start=0;perm=list(range(n))
    if mode=='permuted':
        for d,t in itertools.groupby(range(n),key=lambda i:date(L[i])):
            block=list(t);perm[block[0]:block[-1]+1]=sorted(block,key=lambda i:sha('shuffle/'+L[i]))
    X=[L[i] for i in perm]
    for i,l in enumerate(X):
        if not same[i]:
            if i:base=np.maximum(base,np.maximum(off,on))
            off=np.full_like(base,neg);on=off.copy()
        c=features(l)[2];h=tokens('@'+date(l)+'\n')
        score=benefit(l);bonus=0
        if same[i] and mode!='linear':
            bonus=.5*min(score,benefit(X[i-1]))*((1-2*jacc(l,X[i-1])) if mode in ('signed','permuted') else 1)
        alt=np.full_like(base,neg)
        if c+h<=C:alt[c+h:]=base[:C+1-c-h]
        nxt=np.full_like(base,neg)
        if c<=C:nxt[c:]=np.maximum(off[:C+1-c],on[:C+1-c]+bonus)
        # Store choices as five bits per budget. 0 base, 1 skip, 2 take.
        code=(on>off).astype('u1')

        if c<=C:code[c:]|=((on[:C+1-c]+bonus>off[:C+1-c]).astype('u1')<<2)
        code|=((nxt>alt).astype('u1')<<3)
        off,on=np.maximum(off,on),np.maximum(nxt,alt)+score
        code|=((np.maximum(off,on)>base).astype("u1")<<1)
        code|=((on>off).astype("u1")<<4)
        arcs.append((code,c,h))
    ans=np.maximum(base,np.maximum(off,on));j=int(np.argmax(ans));opt=float(ans[j])
    state=3;take=[]
    for i in range(n-1,-1,-1):
        code,c,h=arcs[i];v=int(code[j])
        if state==3:state=(1+((v>>4)&1)) if v&2 else 0
        if state==1:state=1+(v&1)
        elif state==2:
            take.append(perm[i]);j-=c
            if v&8:state=1+((v>>2)&1)
            else:state=0;j-=h
        if not same[i]:
            assert state==0
            state=3
    assert j==0
    lines=[L[i] for i in sorted(take)]
    assert tokens(pack(lines))==int(np.argmax(ans))
    return lines,opt
def priorities(L,mode):
    same=neighbors(L)
    for i,l in enumerate(L):
        q=price(l)
        if mode=='neighbor':q+=.5*max([price(L[j]) for j in (i-1,i+1) if 0<=j<len(L) and same[max(i,j)]] or [0])
        if mode=='overlap':
            seen=[j for j,s in enumerate(L) if date(l)!=date(s)]
            q*=1+.5*max((jacc(l,L[j]) for j in seen),default=0)
        yield q
def select(L,C,mode,seed=0):
    codec=prefix if mode=='prefix' else pack
    if not C or tokens(codec(L))<=C:return L
    if mode in ('linear','joint','signed','permuted'):return dp(L,C,mode)[0]
    if mode in ('day','cluster'):
        units=[list(v) for _,v in itertools.groupby(range(len(L)),key=lambda i:date(L[i]))]
    else:units=[[i] for i in range(len(L))]
    if mode in ('cluster','random'):
        weights=[sha(str(seed)+'/'+(date(L[u[0]]) if mode=='cluster' else L[u[0]])) for u in units]
    elif mode=='day':
        weights=[-sum(benefit(L[i]) for i in u)/(sum(features(L[i])[2] for i in u)+tokens('@'+date(L[u[0]])+'\n')) for u in units]
    else:weights=[-v for v in priorities(L,mode)]
    used=set();spent=0;take=[]
    for k in sorted(range(len(units)),key=lambda k:(weights[k],-k)):
        g=units[k];d=date(L[g[0]])
        # Prefix coding depends on both adjacent accepted lines, so account its exact marginal separately.
        if mode=='prefix':
            i=g[0];pos=bisect.bisect(take,i)
            prev=take[pos-1] if pos else None
            nxt=take[pos] if pos<len(take) else None
            def charge(a,b):
                if b is None:return 0
                full,key,r=body(L[b])
                return tokens((r if key and a is not None and date(L[a])==date(L[b]) and body(L[a])[1]==key else full)+'\n')
            amount=charge(prev,i)+charge(i,nxt)-charge(prev,nxt)
        else:amount=sum(features(L[i])[2] for i in g)
        if d not in used:amount+=tokens('@'+d+'\n')
        if spent+amount<=C:
            if mode=='prefix':take.insert(pos,i)
            else:take.extend(g)
            used.add(d);spent+=amount
    out=[L[j] for j in sorted(take)]
    assert spent==tokens(codec(out))<=C
    return out
import bisect
def update(s,arrivals,cap,mode,seed=0):
    old=(restore if mode=='prefix' else unpack)(s)
    if mode in ['density','diverse','fifo','old','detail']:lines=choose(old,arrivals,cap,mode)
    else:lines=select(old+arrivals,cap,mode,seed)
    state=(prefix if mode=='prefix' else pack)(lines)
    assert (restore if mode=='prefix' else unpack)(state)==lines
    return state
