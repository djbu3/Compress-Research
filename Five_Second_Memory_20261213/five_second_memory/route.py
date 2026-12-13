"""Pure word and name routing. No grammar parser, subject supervision, or trained embeddings."""
import numpy as np
import re,math
from collections import Counter,defaultdict
from free import token,STOP,unit,words
from bridge import Graph
def stem(w):
    return re.sub(r'(ing|ed|es|s)$','',w) if len(w)>4 else w
def named(t):return [a.lower() for a in re.findall(r'\b[A-Z][a-z]+\b',t) if a.lower() not in STOP]
def stamps(t):return re.findall(r'\d{4}-\d\d-\d\d',t)
class Route:
    def __init__(self,records,mode):
        self.mode=mode
        self.seqs=[named(d) for d in records]
        self.tok=[Counter(token(d,'stem')) for d in records]
        self.norm=np.array([max(1,sum(s.values()))**.5 for s in self.tok])
        self.inv=defaultdict(list);self.starts=defaultdict(list)
        self.dates=list(map(stamps,records))
        for i,r in enumerate(self.seqs):
            if mode=='swap':r.reverse()
            if r:self.starts[r[0]].append(i)
            for w in set(r):self.inv[w].append(i)
        if mode in ['morph','punct','source','local']:self.g=Graph(records)
    def rank(self,text,cost,bm):
        md=self.mode;ts=token(text,'stem');qs=Counter(ts)
        z=np.array([sum(min(f[w],c) for w,c in qs.items()) for f in self.tok])/self.norm
        v=unit(bm)+unit(z)
        orig=np.argsort(-v,kind='stable')
        if md in ['morph','punct']:
            return self.g.walk('gated',re.sub(r'\d',' ',text) if md=='punct' else text,cost,v)
        anchors=[t for t in named(text) if t in self.starts]
        if not anchors:return orig
        w=anchors[0];dates=set(stamps(text));eligible=self.starts[w]
        def append(seq):
            if md=='redundancy':
                unique=[];seen=set()
                for j in orig:
                    key=tuple(k for k in self.tok[j] if not k.isdigit())
                    if key not in seen:unique.append(j);seen.add(key)
                seq+=unique
            if md=='diverse':
                s=set(self.seqs[i][0] for i in seq if self.seqs[i])
                for j in orig:
                    if self.seqs[j] and self.seqs[j][0] not in s:
                        seq.append(j);s.add(self.seqs[j][0])
            return np.asarray(list(dict.fromkeys(seq+orig.tolist())))
        adj=0.*v
        if md=='local':
            for r in qs:
                val=np.array([r in self.tok[i] for i in eligible])
                adj[eligible]+=val*np.log((1+len(val))/(1+val.sum()))
        if md in ['local','source']:
            vv=v+unit(adj);vv[eligible]+=5
            idx=self.g.walk('gated',text,cost,vv)
            return append(list(idx[:2]))
        if md=='early' and len(self.seqs[orig[0]])<2:return orig
        active=list(ts);said=set();seq=[]
        for depth in range(2 if md=='onehop' else 3):
            options=[i for i in (self.inv[w] if md=='balance' else self.starts[w]) if i not in seq]
            if not options:break
            def benefit(i):
                known=self.tok[i];res=[t for t in active if t not in said and t in known]
                score=sum(1 for t in set(res) if not t.isdigit() or md!='defer')
                if md in ('role','ordered') and (depth==0 or md=='ordered'):
                    pivot=ts.index(anchors[0]) if anchors[0] in ts else 0
                    score+=sum(4/(1+abs(ts.index(t)-pivot)) for t in set(res) if not t.isdigit())
                if md=='whole' and not set(active)-said-set(known):score+=3
                if md in ['clock','defer'] and dates:
                    hit=len(dates.intersection(self.dates[i]))
                    score+=hit*(5 if md=='clock' or depth else .5)
                return score+.2*v[i]
            best=max(options,key=benefit)
            if depth and md=='backoff' and benefit(best)<1:return orig
            if depth and benefit(best)<1:break
            seq.append(best)
            if md=='reuse':
                for t in self.tok[best]:
                    if t in active:active.remove(t)
            else:said.update(self.tok[best])
            if md in ('clock','defer') and dates.intersection(self.dates[best]):
                seq.extend(i for i in sorted(options,key=benefit,reverse=True) if i!=best and (dates-set(self.dates[best])).intersection(self.dates[i]))
                break
            opts=[t for t in self.seqs[best] if t!=w and t in self.starts]
            if not opts:break
            w=opts[-1]
        return append(seq)
def prepare(key,I):I.routes=Route(I.docs,key)
def rankdoc(key,q,v,I,text):
    kept=np.array([t not in STOP for t in I.vocab])
    return I.routes.rank(text,I.c,I.bm@(q*kept))
