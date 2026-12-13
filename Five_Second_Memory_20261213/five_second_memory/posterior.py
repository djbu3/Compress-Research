"""Closed-pool decision rules on independent program probabilities. No evaluator calls."""
from neural.adapter import load
from neural import study as ns
import rank,numpy as np,re
from functools import lru_cache
@lru_cache(None)
def weights(k):return load(k)
def prepare(key,I):
    I.model=weights(key.split('-')[0])
    ns.prepare(I)
def cues(t,blind):
    w=rank.words(t)
    ls=[1 if x in ('mentor','adviser') else 2 for x in w if x in ('mentor','adviser','partner','collaborator')]
    if len(ls)==2 and len(set(ls))==2:
        return tuple(ls if "'s " in t and not blind else ls[::-1])
    return ()
def decode(model,I,v,text):
    start=next((I.people[w] for w in rank.words(text) if w in I.people),None)
    dates=re.findall(r'\d{4}-\d\d-\d\d',text)
    y,p=ns.predict(model,I.model,text,I.people)
    return start,dates,y,p
def options(I,start,dates,p):
    routes=[]
    for a,b in ns.PREFIXES:
        who,slots=ns.arms(I,start,(a,b),'normal')
        if len(slots)!=int(a>0)+int(b>0):continue
        for j,val in enumerate(p[2][0]):
            end=ns.terminal(I,who,j,dates,'normal')
            if not end:continue
            routes.append((float(p[0][0,a]*p[1][0,b]*val),tuple(dict.fromkeys(slots+end))))
    return sorted(routes,key=lambda r:-r[0])[:8]
def exact(routes,c,B=80):
    states={frozenset():0}
    for _,g in routes:
        for S in list(states):
            T=S.union(g)
            if T not in states:
                k=sum(int(c[j]) for j in T)
                if k<=B:states[T]=k
    def value(S):return sum(p for p,g in routes if S.issuperset(g)),-states[S]
    return max(states,key=value)
def rankdoc(key,q,v,I,text):
    model,mode=key.split('-');base=rank.ix(v)
    who,dates,y,p=decode(model,I,v,text)
    if not who:return base
    def finish(s):return np.asarray(list(dict.fromkeys(list(s)+list(base))))
    if mode in ('bits','blind','fixed','guard','top'):
        seq=y[:2];order=cues(text,mode=='blind')
        if sorted(seq)==[1,2]:
            if mode=='fixed':seq=(1,2)
            elif mode in ('bits','blind','guard') and order:seq=order
        subj,links=ns.arms(I,who,seq,'normal')
        main=links+ns.terminal(I,subj,y[2],dates,'normal')
        if mode!='guard':return finish(main)
    routes=options(I,who,dates,p)
    flat=list(dict.fromkeys(j for _,g in routes for j in g))
    if mode=='guard':return finish(main+flat)
    if mode=='list':return finish(flat)
    if mode in ('mass','flat'):
        score=np.zeros(I.n)
        for z,g in routes:
            for i in g:score[i]=score[i]+z if mode=='mass' else max(score[i],z)
        return rank.ix(score+rank.scale(v)*1e-14)
    if mode=='exact':
        best=exact(routes,I.c)
        return finish([i for i in flat if i in best]+flat)
    if mode=='greedy':
        picked=[];rem=80
        while routes:
            def cost(g):return sum(int(I.c[j]) for j in g if j not in picked)
            z,g=max(routes,key=lambda x:x[0]/max(1,cost(x[1])))
            routes.remove((z,g))
            if cost(g)<=rem:
                rem-=cost(g);picked.extend(j for j in g if j not in picked)
        return finish(picked+flat)
    raise KeyError(mode)
