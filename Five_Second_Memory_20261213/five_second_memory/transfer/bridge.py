"""Question-dependent passage links. This module operates on text alone.
The external adapter uses the supplied ranking score and the same residual rule.
"""
import re, numpy as np,hashlib
from collections import Counter
from math import log
TOKEN=re.compile('[A-Za-z]+|[0-9]+')
STOP=set('the as did of what does where do was by on which and at is an a i to for in it'.split())
def order(v):return np.argsort(-np.asarray(v),kind='stable')
def scaled(v):return v/max(1e-10,v.max())
def seed(t):return int(hashlib.sha256(t.encode()).hexdigest()[:8],16)
class Graph:
    def __init__(self,records):
        self.n=len(records)
        a=[TOKEN.findall(x) for x in records]
        self.names=[{v.lower() for v in l if v.istitle() and v.lower() not in STOP} for l in a]
        self.first=[next((v.lower() for v in l if v.istitle() and v.lower() not in STOP),'') for l in a]
        self.tokens=[set(v.lower() for v in l)-STOP for l in a]
        f=Counter(t for s in self.tokens for t in s)
        self.idf={t:log((1+self.n)/(n+.5)) for t,n in f.items()}
        self.df=f
        self.length=[sum(self.idf[t]**2 for t in s)**.5 for s in self.tokens]
        self.inv={}
        for i,r in enumerate(self.tokens):
            for t in r:self.inv.setdefault(t,set()).add(i)
        self.byname={}
        for i,r in enumerate(self.names):
            for t in r:self.byname.setdefault(t,set()).add(i)
        perm=np.random.default_rng(785).permutation(self.n);self.perm=perm
    def walk(self,mode,question,costs,scores):
        v=scaled(np.asarray(scores));base=order(v);root=base[0]
        q=set(TOKEN.findall(question.lower()))-STOP
        terms=self.tokens if mode in ('similar','outside','token') else self.names
        buckets=self.inv if terms is self.tokens else self.byname
        def mass(u):return sum(self.idf.get(t,0) for t in sorted(u))
        def neighbors(i,seen,query):
            edges=terms[i] if mode in ('similar','unmasked') else terms[i]-query
            if mode=='unique':edges={t for t in edges if self.df[t]>2}
            if mode=='oriented':edges={t for t in edges if t!=self.first[i]}
            dest=set().union(*(buckets[t] for t in edges))-{i}
            if mode=='sentinel':dest={self.perm[j] for j in dest}
            if mode=='random' and dest:
                dest=set(np.random.default_rng(seed(question)).choice(self.n,len(dest),False))
            if mode=='oriented':dest={j for j in dest if self.first[j] in edges}
            residual=q-seen;rank=[]
            for j in dest-{root,i}:
                extra=mass(self.tokens[j]&residual)
                if mode in ('similar','outside'):
                    shared=sum(self.idf[t]**2 for t in sorted(self.tokens[j]&edges))
                    score=shared/max(.01,self.length[i]*self.length[j])
                elif mode in ('capital','unmasked','random'):score=v[j]
                else:
                    if extra<=0 and mode!='residual':continue
                    score=extra+.001*v[j]
                    if mode=='mutual':
                        candidates=set().union(*(buckets[t] for t in terms[j]-q))-{j}
                        if candidates and max(v[h] for h in candidates)>v[i]:continue
                    if mode in ('fan','weakest','cheap'):
                        own=mass((self.tokens[i]&q)-self.tokens[j])
                        score=(min(own,extra) if mode=='weakest' else mass(q&self.tokens[i])+extra)+.01*(v[i]+v[j])
                        if mode=='cheap':score/=max(1,costs[i]+costs[j])
                rank.append((-score,int(j)))
            return sorted(rank)
        def result(seq):return np.array(list(dict.fromkeys(list(seq)+list(base))))
        k=6 if mode in ('fan','weakest','cheap') else 3 if mode in ('relaxed','conserve') else 1
        opts=[]
        for ix,i in enumerate(base[:k]):
            seen=q&self.tokens[i];a=neighbors(i,seen,q)
            if not a:continue
            s,j=a[0]
            if mode in ('fan','weakest','cheap'):
                opts.append((s,ix,j));continue
            if mode=='gated' and not (q-seen):return base
            if mode=='penalty' and -s < mass(q&self.tokens[base[min(self.n-1,1)]]):return base
            if mode=='conserve':return result([*base[:ix+1],j])
            if mode=='two':return result([i]+[b[1] for b in a[:2]])
            if mode=='chain':
                extra=neighbors(j,seen|self.tokens[j],q|terms[i])
                return result([i,j]+[t[1] for t in extra[:1]])
            return result([i,j])
        if not opts:return base
        _,ix,j=min(opts)
        return result([base[ix],j])
def prepare(key,I):I.g=Graph(I.docs)
def rankdoc(key,q,v,I,text):
    keep=np.array([w not in STOP for w in I.vocab])
    return I.g.walk(key,text,I.c,I.bm@(q*keep))
