"""Matched intervention learner. Inputs carry no per-example reference markers except @ mentions."""
from train import *
from scorer import cost
from dataclasses import replace
from functools import lru_cache
ORIENT=['orient','straight','orientcf','orientnoise','orientationcontrol']
class PathNet(Slot):
    def __init__(self,n,arch,task,orient):
        super().__init__(n,arch,task)
        if orient and task=='ask':
            self.sizes=Q+(2,);self.head=nn.Linear(self.d,sum(self.sizes))
class Directed(Agent):
    def __init__(self,models,voc,variant):
        super().__init__(models,voc);self.variant=variant
    def ask(self,texts):
        pred=self.outputs(texts,'ask');out=[]
        for line,row in zip(texts,pred):
            a=mentions(line)[0];p=row[:3]+[3];p=p[:p.index(3)]
            if len(row)>5 and self.variant not in ['orientationcontrol','straight'] and row[5]:p=p[::-1]
            out.append((a,tuple(p),row[3],row[4]))
        return out
def alternate(record,kind):
    f,c=record;a,r,b,d,s=f;style,v,rev,imp,z,n,k=c
    if kind=='modepair':
        return ((a,r,b,d,(s+1)%3),c) if r!=2 else record
    return ((b,r,a,d,s),(style,v,1-rev,imp,z,n,k))
def askflip(p):
    a,r,d,s,v,voc,f=p
    if len(r)==2 and set(r)=={0,1}:return a,r[::-1],d,s,v,voc,f
    return a,r,d,s,1-v,voc,f
def qexample(p,key):
    text,y=query(p)
    if key in ORIENT:
        flip=1-p[4]
        if flip and key!='orientationcontrol':
            y[:len(p[1])]=y[:len(p[1])][::-1]
        y.append(flip)
    return text,y
def teach(f,c,i,kind):
    r=random.Random(990+i)
    alt=(r.randrange(3),c[1],r.randrange(2),r.choice([0,0,1,2,3]),c[4],r.randrange(2),r.randrange(9))
    choices=[writer(f,z) for z in (c,alt)]
    return (min if kind=='shortest' else max)(choices,key=lambda z:cost(z[0]+'\n'))
@lru_cache(None)
def build(key,n):
    w,q=examples(n=n);cw=key in ['cfwrite','cfboth','unpaired','margin','modepair']
    cq=key in ['cfask','cfboth','unpaired','margin','orientcf']
    # All paired experiments share the underlying draw. Retain one member of each adjacent pair.
    if cw:w=[b for f in w[::2] for b in (f,alternate(f,key))]
    if cq:q=[b for p in q[::2] for b in (p,askflip(p))]
    a=[teach(f,c,i,key) if key in ('shortest','longest') else writer(f,c) for i,(f,c) in enumerate(w)]
    b=[qexample(p,key) for p in q]
    return {'write':(a,cw),'ask':(b,cq)}
def bound(key,seed,lr,steps,n,arch='cnn'):
    _,voc=data(n)
    rows=build(key,n);stats={};models={}
    for task,(row,pair) in rows.items():
        start=perf_counter();init=seed+int(task=='ask')
        x,y=tensor(row,voc);length=36 if task=='write' else 32
        assert x.shape[1]<=length
        x=F.pad(x,(0,length-x.shape[1]))
        t.manual_seed(init)
        m=PathNet(len(voc)+2,arch,task,key in ORIENT)
        opt=Adam(m,lr)
        if key=='orientnoise' and task=='ask':y[:,-1]=y[t.randperm(n),-1]
        weight=t.ones(n)
        paired=pair and key!='unpaired'
        bs=batches(n//2,steps,303,24) if paired else batches(n,steps,303)
        losses=[]
        for step,ids in zip(range(steps),bs):
            if paired:ids=t.stack([2*ids,2*ids+1],1).flatten()
            if key=='residual' and step==steps//2:
                with t.no_grad():
                    d=sum(F.cross_entropy(h,y[:,j],reduction='none') for j,h in enumerate(m(x)))+.05
                    weight=d/d.mean()
            pred=m(x[ids]);Y=y[ids]
            per=sum(F.cross_entropy(h,Y[:,j],reduction='none') for j,h in enumerate(pred))
            loss=(per*weight[ids]).mean()
            if key=='margin':
                hinge=0.
                for j,h in enumerate(pred):
                    other=Y[t.arange(len(Y))^1,j]
                    hinge=hinge+F.relu(1+h.gather(1,other[:,None]).squeeze(1)-h.gather(1,Y[:,j,None]).squeeze(1)).mul(other!=Y[:,j]).mean()
                loss=loss+.5*hinge
            m.zero_grad(set_to_none=True);loss.backward();opt.step();losses.append(loss.item())
        m.eval();models[task]=m
        stats[task]=dict(sec=perf_counter()-start,params=sum(z.numel() for z in m.parameters()),loss=losses)
    return Directed(models,voc,key),stats
