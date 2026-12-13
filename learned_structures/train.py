"""Generate only training-world supervision and fit independent writer and reader."""
from functools import lru_cache
from time import perf_counter
from nets import *
import synth,random
from itertools import product
from dataclasses import replace
def examples(seed=70,n=768):
    w=[];q=[]
    for h in range(16):
        c=synth.Setting(topo=h%2,vocab=(h//2)%2)
        people,edges=synth.graph(seed+h,c)
        u=random.Random(819+h)
        for i in range(n//16):
            f=u.choice(edges)
            cfg=synth.wording(seed+h,c,i,f,u.choice([z for z in people if z not in (f[0],f[2])]))
            w.append((f,cfg))
            while True:
                rels=tuple(u.choices((0,1),k=u.randint(1,3)))
                if u.random()<.24:rels=rels[:-1]+(2,)
                if rels==(0,1,0):continue
                a=u.choice(people);date=u.randrange(2)
                st=u.choice((0,0,0,1,2)) if rels[-1]!=2 else 0
                path=synth.trace(edges,a,rels,date,st)
                if len(set(path))==len(rels):break
            q.append((a,rels,date,st,u.randrange(2),c.vocab,0))
    return w,q
def writer(f,cfg):
    line=synth.surface(f,*cfg);names=mentions(line)
    return line,[names.index(f[0]),names.index(f[2]),f[1],f[4]]
def query(p):
    return synth.question(*p),list(p[1])+[3]*(3-len(p[1]))+[p[2],p[3]]
@lru_cache(None)
def data(n=768):
    w,q=examples(n=n)
    rows={'write':[writer(*z) for z in w],'ask':[query(z) for z in q]}
    voc={v:i+2 for i,v in enumerate(sorted(set(z for group in rows.values() for s,_ in group for z in tokens(s))))}
    return rows,voc
def tensor(rows,voc):
    x,_=encode([s for s,_ in rows],voc);y=t.tensor([r for _,r in rows])
    return x,y
class Adam:
    def __init__(self,model,lr):
        self.lr=lr;self.params=list(model.parameters());self.n=0
        self.m=[t.zeros_like(p) for p in self.params];self.v=[t.zeros_like(p) for p in self.params]
    @t.no_grad()
    def step(self):
        self.n+=1
        for p,m,v in zip(self.params,self.m,self.v):
            g=p.grad
            if g is None:continue
            m.lerp_(g,.1);v.mul_(.999).addcmul_(g,g,value=.001)
            p.addcdiv_(m,v.sqrt().div_((1-.999**self.n)**.5).add_(1e-8),value=-self.lr/(1-.9**self.n))
def batches(n,steps,seed,bs=48):
    gen=t.Generator().manual_seed(seed)
    for i in range(0,steps,n//bs):
        for ids in t.randperm(n,generator=gen).split(bs):yield ids
def fit(arch,task,seed,lr,steps,n,shuffle=False):
    rows,voc=data(n)
    x,y=tensor(rows[task],voc)
    t.manual_seed(seed+int(task=='ask'))
    m=Slot(len(voc)+2,arch,task);opt=Adam(m,lr)
    if shuffle:y=y[t.randperm(n)]
    losses=[]
    for _,ids in zip(range(steps),batches(n,steps,303)):
        z=m(x[ids]);loss=sum(F.cross_entropy(h,y[ids,i]) for i,h in enumerate(z))
        m.zero_grad(set_to_none=True);loss.backward();opt.step()
        losses.append(loss.item())
    m.eval()
    return m,losses
def baseline(arch,seed,lr,steps,n):
    models={};stats={}
    for task in ['write','ask']:
        start=perf_counter();m,losses=fit('cnn' if arch=='shuffle' else arch,task,seed,lr,steps,n,arch=='shuffle')
        stats[task]=dict(params=sum(p.numel() for p in m.parameters()),sec=perf_counter()-start,loss=losses)
        models[task]=m
    return Agent(models,data(n)[1]),stats
