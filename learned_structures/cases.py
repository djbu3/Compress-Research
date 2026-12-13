"""Evaluation only. Convert reference labels into predicted storage schema before scoring."""
from scorer import *
from dataclasses import replace
import re
def lexical(w,c,action):
    obs,gold,q=w;keys=synth.LEX[c.vocab]
    if action in ('nonce','mixed','aliases','renamed','filler'):
        keypair=('lunor','bexin') if action in ('nonce','mixed') else ('zuron','velki')
        replace_words=lambda s:re.sub(r'\b('+keys[0]+'|'+keys[1]+r')\b',lambda m:keypair[keys.index(m[0])],s)
        if action=='aliases':
            # Same role, distinct unseen synonyms. The strings encode no mapping.
            alt=('tavik','norix')
            q=[(re.sub(r'\b('+keys[0]+'|'+keys[1]+r')\b',lambda m:alt[keys.index(m[0])],x),*tail) for x,*tail in q]
        else:q=[(replace_words(x),*tail) for x,*tail in q]
        obs=[(t,[replace_words(x) for x in lines]) for t,lines in obs]
        if action in ('mixed','filler'):
            obs=[(t,['Foz. '+x for x in lines]) for t,lines in obs]
            q=[('Foz. '+x,*tail) for x,*tail in q]
        keys=keypair
    return (obs,gold,q),keys
def literal(w,keys):
    obs,gold,q=w
    def key(r):return keys[r] if r!=2 else r
    f=lambda p:(p[0],key(p[1]),*p[2:])
    return obs,[tuple(f(p) for p in g) for g in gold],[(x,a,tuple(map(key,r)),t,s,tuple(f(p) for p in path),tag) for x,a,r,t,s,path,tag in q]
def getworld(case,i):
    base='id' if case in ('nonce','mixed') else ('test' if case in ('renamed','aliases','filler') else case)
    seed,c=synth.split(base,i)
    w,keys=lexical(synth.world(seed,c),c,case)
    return seed,w,keys
def evaluate(a,key,cases,offset):
    rows=[]
    for case,n in cases.items():
        for i in range(offset,offset+n):
            seed,w,keys=getworld(case,i)
            if key.startswith('ptr'):
                import pointer
                if pointer.selected(key):w=literal(w,keys)
            z=measure(key,w,a,a)
            z.update(seed=seed,case=case)
            rows.append(z)
    return rows
