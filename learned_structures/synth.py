"""Ground truth, rendering and sampling only. Never imported by a deployed model."""
from random import Random
from itertools import product
from dataclasses import dataclass,replace
from functools import lru_cache
from pathlib import Path
import runpy
ancestor=runpy.run_path(str(next(Path('..').glob('Five_Second*/five_second_memory/world.py'))))
links=ancestor['_links']
NAMES=ancestor['NAMES']
R=('mentor','partner','parent')
LEX=(R,('adviser','collaborator','parent'),('coach','teammate','parent'))
DATES=('January','April')
@dataclass(frozen=True)
class Setting:
    topo:int=0
    vocab:int=0
    form:int=0
    order:int=-1
    changes:int=6
    distract:bool=True
    implicit:float=.35
    repeats:int=5
    modes:bool=True
    depth:int=0
    name:int=0
def rand(*k):return Random(repr(k))
def graph(seed,c):
    people=rand(seed,'people').sample(NAMES[c.name].split(),10)
    elder=rand(seed,'elder').sample('Will Aya Flo Ken Nick Otto Leah Kyle Zoya Imre'.split(),10)
    assert not set(people)&set(elder)
    e=links(c.topo,rand(seed,'link'),10)
    edges=[]
    for i,a in enumerate(people):
        edges.append((a,2,elder[i],0,0))
        for role,j in enumerate(e[i]):
            edges.append((a,role,people[j],0,0))
            if c.distract:
                r=rand(seed,'status',i,role)
                for s,b in enumerate(r.sample([z for z in people if z not in (a,people[j])],2),1):
                    edges.append((a,role,b,0,s))
    for i,t in rand(seed,'change').sample(list(product(range(10),range(2))),c.changes):
        unavailable={people[i],*[b for a,k,b,_,_ in edges if a==people[i] and k==t]}
        edges.append((people[i],t,rand(seed,'next',i,t).choice([z for z in people if z not in unavailable]),1,0))
    if c.distract and c.changes:
        for i,r in ((1,1),(4,0),(7,1),(8,0)):
            s=1+i%2
            blocked={people[i],*[b for a,k,b,_,_ in edges if a==people[i] and k==r]}
            edges.append((people[i],r,rand(seed,'newstatus',i).choice([b for b in people if b not in blocked]),1,s))
    return people,edges
def surface(f,style,vocab,reverse,implicit,other,noise,kin):
    a,r,b,t,s=f
    x,y=('@'+b,'@'+a) if reverse else ('@'+a,'@'+b)
    role=LEX[vocab][r]
    intro=('A: Were you talking about @'+other+'? B: No, about '+x+'. ' if implicit else 'B: ')
    if implicit==2:intro='A: Was it '+x+'? B: Yes, not @'+other+'. '
    if implicit==3:intro='A: How about '+x+'? B: '
    X='They' if implicit else x
    P='Their' if implicit else x+"'s"
    if r==2:
        rword=('parent','mother','father')[kin%3]
        child=('child','daughter','son')[(kin//3)%3]
        body=[(f'{P} {rword} is {y}',f'{X} is the {rword} of {y}'),
              (f'{X} is the {child} of {y}',f'{P} {child} is {y}'),
              (f'{X} calls {y} a {rword}',f'{X} calls {y} a {child}'),
              (f'{X} is a child of {y}',f'{X} is a parent of {y}'),
              (f'{X} was raised by {y}, their {rword}',f'{X} raised {y}, their {child}'),
              (f'{X} is {y}\'s {child}',f'{X} is {y}\'s {rword}')][style][reverse]
    else:
        body=[(f'{P} {role} is {y}',f'{X} is the {role} of {y}'),
              (f'{X} picked {y} as a {role}',f'{X} was picked by {y} as a {role}'),
              (f'{X} has {y} as a {role}',f'{X} is {y}\'s {role}'),
              (f'{X} named {y} as a {role}',f'{X} was named by {y} as a {role}'),
              (f'{X} works with {y} as their chosen {role}',f'{X} serves as the {role} for {y}'),
              (f'{X} selected {y} for the {role} role',f'{X} took the {role} role for {y}')][style][reverse]
    if implicit:
        for v,w in [('is','are'),('has','have'),('calls','call'),('was','were'),('works','work'),('serves','serve')]:
            body=body.replace('They '+v+' ','They '+w+' ')
    status=[('Confirmed', 'Only a possibility', 'It is not true that'),('I can confirm','They are hoping for this','They ruled this out'),
        ('I heard for sure','A tentative idea only','That claim was denied')][noise][s]
    return intro+status+' — '+body+'.'+(' A: What about @'+other+'?' if implicit==3 else '')
def wording(seed,c,i,f,other):
    u=rand(seed,'write',i)
    style=rand(seed,"style",i).choice(((0,1,2),(3,),(4,5))[c.form])
    return style,c.vocab,u.randrange(2),(1+rand(seed,'pronoun',i).randrange(3)) if u.random()<c.implicit else 0,other,u.randrange(2) if c.form!=2 else 2,u.randrange(9)
def question(a,rels,t,s,forward,vocab,form):
    labels=[LEX[vocab][r] for r in rels]
    desc='@'+a
    for word in labels:
        desc=desc+"'s "+word if forward else 'the '+word+' of '+desc
    if not form:return f'In {DATES[t]}, who was '+('confirmed as ','only considered as ','ruled out as ')[s]+desc+'?'
    if form==1:return f'For {DATES[t]}, '+('identify ','give the possible candidate for ','who was excluded as ')[s]+desc+'?'
    return f'Who is '+('definitely ','possibly ','explicitly rejected as ')[s]+desc+f' in {DATES[t]}?'
def trace(edges,a,rels,t,s=0):
    out=[]
    for i,r in enumerate(rels):
        v=s if i==len(rels)-1 else 0
        choices=[f for f in edges if f[0]==a and f[1]==r and f[3]<=t and f[4]==v]
        if not choices:return ()
        f=max(choices,key=lambda z:z[3])
        out.append(f);a=f[2]
    return tuple(out)
@lru_cache(256)
def world(seed,c):
    people,edges=graph(seed,c)
    # Six successive chunks. Reconfirmations are literal re-reports in the same month.
    obs=[];gold=[]
    for t in (0,1):
        lines=[];rows=[f for f in edges if f[3]==t]
        repeat=rand(seed,'repeat',t).sample(rows,min(len(rows),c.repeats))
        for i,f in enumerate(rows+repeat):
            other=rand(seed,'other',t,i).choice([n for n in people if n not in (f[0],f[2])])
            cfg=wording(seed,c,1000*t+i,f,other)
            lines.append((surface(f,*cfg),f))
        rand(seed,'shuffle',t).shuffle(lines)
        if not lines:continue
        for j in range(3):
            piece=lines[j*len(lines)//3:(j+1)*len(lines)//3]
            if piece:
                obs.append((t,tuple(z[0] for z in piece)))
                gold.append(tuple(z[1] for z in piece))
    queries=[]
    def add(a,seq,t,s,fw,tag):
        path=trace(edges,a,seq,t,s)
        if not path or len(set(path))<len(seq):return False
        queries.append((question(a,seq,t,s,fw,c.vocab,c.form),a,seq,t,s,path,tag))
        return True
    for i,a in enumerate(people):
        u=rand(seed,'ask',i)
        fw=u.randrange(2) if c.order<0 else c.order
        t=i%2
        for seq in ((0,1),(1,0)):assert add(a,seq,t,0,fw,'mirror')
        k=1+i%3 if not c.depth else c.depth
        s=1+(i//2)%2 if c.distract and c.modes and i%5<3 else 0
        opts=list(product((0,1),repeat=k))
        if not s:opts=[p[:-1]+(2,) for p in opts]
        u.shuffle(opts)
        assert any(add(a,z,1-t,s,fw,'status' if s else 'family') for z in opts)
    for a,r,b,t,s in [e for e in edges if e[3] and not e[4]]:
        for m in (0,1):assert add(a,(r,),m,0,rand(seed,a,r,'q').randrange(2) if c.order<0 else c.order,'update')
    queries.sort(key=lambda q:q[6]!="mirror")
    return tuple(obs),tuple(gold),tuple(queries)
def split(s,i):
    if s in ('test','newlex','newsyntax'):
        c=Setting(topo=2+i%2,name=2+i%2,form=2 if s=='newsyntax' else 0,vocab=2 if s=='newlex' else 0)
        return 9000+i,c
    c=Setting(topo=i%2,vocab=(i//2)%2)
    c=replace(c,**{'id':{},'syntax':{'form':1},'implicit':{'implicit':1.},'clean':{'implicit':0.,'distract':False},'swap':{'order':1},'drift':{'changes':16},'nochange':{'changes':0},'neg':{'modes':False},'bare':{'implicit':0.},'three':{'depth':3},'one':{'depth':1},'nested':{'order':0},'plain':{'vocab':0},'lex':{'vocab':1},'unique':{'repeats':0}}[s])
    return 2000+i,c
