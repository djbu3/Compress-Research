"""Classical CPU reference rankers. BM25 from the standard RSJ expression with positive IDF.
PPR uses a normalized shared-entity line graph. The restart vector is BM25.
DBRR-style expansion is a transparent proxy in the absence of released allocation code.
MMR greedily trades cosine novelty against normalized lexical relevance.
"""
import numpy as np
from collections import Counter,defaultdict
import re,hashlib
from world import parse
def words(t):return re.findall(r"[a-z]+|[0-9]+",t.lower())
def ix(v):return np.argsort(-np.asarray(v),kind='stable')
def norm(v):
    return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def scale(v):return v/(v.max(axis=-1,keepdims=True)+1e-10)
def rownorm(v):return v/(v.sum(axis=-1,keepdims=True)+1e-10)
def hsh(t):return int(hashlib.sha256(t.encode()).hexdigest()[:8],16)
class Index:
    def __init__(self,docs,cost,variant='default'):
        self.docs=tuple(docs);self.n=n=len(docs);self.c=np.array(cost,dtype=int)
        self.groups=[[parse(s) for s in d.splitlines()] for d in docs]
        self.facts=[g[0] for g in self.groups]
        self.w=[words(d) for d in docs];self.vocab={t:j for j,t in enumerate(sorted(set(sum(self.w,[]))))}
        self.tf=self.vec(self.w)
        self.L=self.tf.sum(1);self.df=(self.tf>0).sum(0)
        self.idf=np.log((n+1)/(.5+self.df))
        self.bm=self.weight(1.5,.75)
        self.dv=norm(self.tf*self.idf)
        # Directed joins and incidence use only visible strings
        self.by=defaultdict(list)
        for i,g in enumerate(self.groups):
            for a,b,c,d,e in g:self.by[a].append(i)
        self.forward=np.zeros((n,n))
        for i,g in enumerate(self.groups):
            for f in g:self.forward[i,self.by.get(f[2],[])]=1
        self.sub=np.array([a[0] for a in self.facts])
        self.obj=np.array([a[2] for a in self.facts])
        self.rel=np.array([a[1] for a in self.facts])
        self.status=np.array([a[4] for a in self.facts])
        self.when=np.array([a[3] for a in self.facts])
        objs={u:i for i,u in enumerate(sorted({f[2] for g in self.groups for f in g}))}
        m=np.zeros((n,len(objs)))
        for i,g in enumerate(self.groups):
            for f in g:m[i,objs[f[2]]]=1
        self.near=self.forward+self.forward.T+(self.sub[:,None]==self.sub)+((m@m.T)>0)
        np.fill_diagonal(self.near,0)
        self.jump=rownorm(self.near)
        self.links=rownorm(self.forward)
    def vec(self,rows):
        v=np.zeros((len(rows),len(self.vocab)))
        for i,l in enumerate(rows):
            for t,c in Counter(l).items():
                if t in self.vocab:v[i,self.vocab[t]]=c
        return v
    def weight(self,k,b):
        return self.idf*(1+k)*self.tf/(self.tf+k*((1-b)+b*self.L[:,None]/max(1.,self.L.mean()))+1e-10)
    def query(self,text):
        q=self.vec([words(text)])[0].clip(0,1);return q,q@self.bm.T
def pagerank(v,A,r=.45,steps=12):
    init=rownorm(v);p=init
    for _ in range(steps):p=r*init+(1-r)*(p@A+(p@(A.sum(1)<.1))*init)
    return p
def greedy_order(v,q,idx,method,n=10):
    z=scale(v);u=q*idx.idf;docs=idx.tf>0;sel=[];d=set()
    for _ in range(min(n,len(v))):
        if method=='mmr':
            score=.7*z-.3*(idx.dv@idx.dv[sel].T).max(1) if sel else z.copy()
        else:
            score=(docs@u+.15*z)/idx.c
        score[sel]=-1e9;i=int(score.argmax());sel.append(i);d.add(i);u[docs[i]]=0
    return np.array(sel+[i for i in ix(v) if i not in d])
def knapsack(v,c,B):
    # Exact additive score knapsack. Grade the remaining ranking after chosen prefix.
    a=np.zeros(B+1);take=np.zeros((len(c),B+1),bool)
    for j,cost in enumerate(c):
        if cost>B:continue
        alt=a[:-cost]+v[j];take[j,cost:]=alt>a[cost:]+1e-12
        a[cost:]=np.maximum(a[cost:],alt)
    bag=set();k=B
    for j in range(len(c)-1,-1,-1):
        if take[j,k]:bag.add(j);k-=c[j]
    return np.array(sorted(ix(v),key=lambda i:i not in bag))
def expand(v,A,ratio=1):
    order=ix(v);out={}
    for i in order:
        if i in out:continue
        out[i]=1;nb=np.flatnonzero(A[i])
        for j in [k for k in nb[ix(v[nb])] if k not in out][:ratio]:out[j]=1
        if len(out)>=16:break
    out.update(dict.fromkeys(order))
    return np.array(list(out))
BASE=['random','lookup','bm25','tfidf','pair','prf','mmr','cover','knap','ppr','direct','neighbor']
def baseline(key,q,v,I,text):
    if key=='random':return np.random.default_rng(hsh(text)).permutation(I.n)
    if key=='lookup':
        terms=set(words(text))
        return ix(np.array([float(set(words(s))<=terms) for s in I.sub]))
    if key=='tfidf':return ix(I.dv@(I.idf*q))
    if key=='bm25':return ix(v)
    if key=='prf':return ix(scale(v)+.4*I.dv@I.dv[ix(v)[:3]].mean(0))
    if key=='pair':
        pair=(v[:-1]+v[1:])*(I.when[:-1]==I.when[1:])
        return ix(np.maximum(v,np.maximum(np.r_[0,pair],np.r_[pair,0]))+.001*v)
    if key in ('mmr','cover'):return greedy_order(v,q,I,key)
    if key=='knap':return knapsack(v,I.c,80)
    if key in ('ppr','direct'):return ix(pagerank(v,I.jump if key=='ppr' else I.links))
    if key=='neighbor':return expand(v,I.forward)
    raise ValueError(key)
def symbolic(q,I,v):
    """Public hand-written parser of the English development schema, following nested roles.
    No use of hidden QA templates, answers, family, generating seed, or hidden edges.
    A language-specific ceiling control, not transferable to arbitrary transcripts."""
    w=words(q);S=set(w);who=[s for s in I.by if s.lower() in S]
    if not who:return ix(v)
    who=who[0];selected=[]
    def matches(rel,pol='confirmed',day=None):
        return [i for i in I.by[who] if any(f[1]==rel and f[4]==pol and (day is None or f[3]==day) for f in I.groups[i])]
    for b in reversed([x for x in w if x in ('mentor','partner')]):
        a=matches(b)
        if not a:break
        k=max(a,key=lambda i:v[i]);selected.append(k)
        who=next(f[2] for f in I.groups[k] if f[1]==b)
    dates=re.findall(r'\d{4}-\d\d-\d\d',q)
    if dates:
        for dt in dates:selected+=matches('base',day=dt)[:1]
    else:
        for key,expr in [('club','club'),('transport','commute ride'),('pet','pet collar'),('brings','bring quantity'),('hobby','pastime gift'),('avoids','ingredient picnic'),('visits','visit')]:
            if S.intersection(expr.split()):
                selected+=matches(key,'denied' if 'rule' in S else 'possible' if 'considering' in S else 'confirmed')[:1]
                break
    return np.array(list(dict.fromkeys(selected+ix(v).tolist())))
