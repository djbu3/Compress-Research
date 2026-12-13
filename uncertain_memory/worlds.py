"""Graph-first controlled data. No memory policy code here."""
from random import Random
from dataclasses import dataclass
from utils8 import *
@dataclass(frozen=True)
class Obs:
    x:str
    y:str
    kind:str
    month:int
    sign:int
    guess:int # 0=x, 1=y, 2=abstain
    key:int   # badge A belongs to index
    track:int
    conf:float
    disagree:int
    text:str
    copies:int
@dataclass(frozen=True)
class Case:
    initial:tuple
    packets:tuple
    truth:tuple
    questions:tuple
def synthetic(seed,regime='base',chains=8):
    g=Random(seed)
    people=g.sample([f'U{a:03d}' for a in range(200)],4*chains)
    facts=[];requests=[]
    for j in range(chains):
        people4=people[4*j:4*j+4]
        roles=g.sample(['guide','parent','partner'],3)
        requests.append((people4[0],roles))
        for i,role in enumerate(roles):
            facts.append((people4[i],people4[i+1],role,g.randrange(2),g.randrange(3)))
    return transmit(g,facts,requests,regime)
def transmit(g,facts,requests,regime):
    g.shuffle(facts)
    obs=[];pack=[[] for _ in range(4)]
    for idx,(a,b,kind,t,s) in enumerate(facts):
        x,y=sorted([a,b]);truth=int(a==y)
        key=g.randrange(2);track=g.randrange(2);easy=g.randrange(2)
        pr=(.62,.90)[easy] if regime!='clean' else 1.
        c=(.60,.95)[easy];guess=truth^int(g.random()>=pr)
        # A second classifier, correct independently 75% of the time.
        disagree=int(guess!=(truth^int(g.random()>=.75)))
        p=(.15,.90)[track]
        if regime=='flip':p=(.9,.15)[track]
        if regime=='silent':p=0
        if regime=='certain':p=1
        arrives=g.random()<p;delay=g.choices(range(4),weights=(20,20,25,35))[0]
        q=.96 if regime!='bad' else .55
        late=truth^int(g.random()>=q)
        if arrives:
            pack[delay].append((idx,'name' if regime=='named' else 'badge', (x,y)[late] if regime=='named' else late^key))
        txt=f"{('January','April')[t]} report. Badge A is {(x,y)[key]}, B is {(x,y)[1-key]}. The {('confirmed','possible','denied')[s]} {kind} link was initially attributed to {(x,y)[guess]}. Check the direction if a follow-up arrives."
        obs.append(Obs(x,y,kind,t,s,guess,key,track,c,disagree,txt,1+int(g.random()<.45)))
    return Case(tuple(obs),tuple(pack),tuple(facts),tuple(requests))
def latevalues(o,packet):
    return packet[2]^o.key if packet[1]=='badge' else int(packet[2]==o.y)
def outcomes(w):
    # Development feedback or retrospective diagnostics only
    seen={j:(t,p) for t,b in enumerate(w.packets,1) for p in b for j in [p[0]]}
    for j,(o,f) in enumerate(zip(w.initial,w.truth)):
        y=int(f[0]==o.y)
        t,p=seen.get(j,(None,None))
        new=latevalues(o,p) if p else o.guess
        base=new if p and p[1]=='name' else o.guess
        yield dict(conf=o.conf,track=o.track,disagree=o.disagree,initial=int(o.guess==y),later=int(new==y),gain=int(new==y)-int(base==y),delay=t,received=int(p is not None))
