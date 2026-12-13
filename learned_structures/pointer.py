"""Training-only alignment from the generator, masked contextual relation tags, literal copying."""
from learn import *
import re
from dataclasses import replace
variants={'ptrDual':'dual','ptrDualClass':'dual','ptrNeg':'negative','ptrClass':'plain','ptrCopy':'plain','ptrMask':'mask','ptrClosedMask':'mask','ptrGlobal':'mask','ptrForward':'mask','ptrRandom':'random','ptrCF':'cf','ptrKeyRule':'mask'}
def selected(k):return k not in ('ptrClass','ptrClosedMask','ptrGlobal','ptrDualClass')
class TagNet(PathNet):
    def __init__(self,n,arch,task,orient):
        super().__init__(n,arch,task,orient);self.local=nn.Linear(self.d,4)
    def forward(self,x):
        reps=self.rep(x)
        return self.head(reps.amax(1)).split(self.sizes,1),self.local(reps.masked_fill((x==0).unsqueeze(-1),0))
def targets(rows,task):
    # Training annotations only. Each mention maps to exactly one role trigger.
    tags=[]
    for line,y in rows:
        words=tokens(line);arr=[]
        for w in words:
            a=1 if w in ['mentor','adviser'] else 2 if w in ['partner','collaborator'] else 3 if w in ['parent','child','mother','father','son','daughter'] else 0
            arr.append(a)
        # Repeated tokens / missing tokens could allow a spurious trigger
        assert [a-1 for a in arr if a]==([y[2]] if task=='write' else [v for v in y[:3] if v!=3])
        tags.append(arr)
    return tags
def tagged(task,n,reg,voc):
    row=build('orientcf' if reg=='cf' else 'orient',n)[task][0]
    x,y=tensor(row,voc);length=36 if task=='write' else 32
    x=F.pad(x,(0,length-x.shape[1]))
    z=t.tensor([u+[0]*(length-len(u)) for u in targets(row,task)])
    if reg!='plain':
        # Mask lexical role slots, never names, on half of the training rows. Same number in random control.
        rng=random.Random(1478)
        for i in range(n):
            if rng.random()<.5:
                pos=[j for j,v in enumerate(z[i].tolist()) if v in [1,2]]
                candidate=[j for j,u in enumerate(x[i].tolist()) if u!=0 and u!=voc['@']]
                wild=random.Random(i+11).sample(candidate,len(pos))
                if reg!='negative':x[i,wild if reg=='random' else pos]=1
        if reg in ('dual','negative'):
            hide=t.rand(x.shape,generator=t.Generator().manual_seed(5521))<.2
            x[(z==0)&(x!=voc['@'])&(x!=0)&hide]=1
    return x,y,z
class Pointer(Directed):
    @t.no_grad()
    def parse(self,texts,task):
        x,seq=encode(texts,self.voc)
        pred,raw=self.models[task](x);Y=t.stack([d.argmax(1) for d in pred],1).tolist()
        tags=raw.argmax(2).tolist()
        strength=(raw[:,:,1:].amax(2)-raw[:,:,0]).tolist()
        out=[]
        for words,best,scores in zip(seq,tags,strength):
            inds=[j for j in range(len(words)) if best[j]]
            if task=='write':inds=[max(range(len(words)),key=lambda j:scores[j])]
            keys=[words[j] if selected(self.variant) and best[j]!=3 else (best[j]-1 if best[j] else '?') for j in inds]
            if self.variant=='ptrKeyRule':
                unknowns=[a for a in words if a not in self.voc]
                if unknowns:keys=unknowns[:1] if task=='write' else unknowns
            out.append(keys)
        return Y,out
    def write(self,texts):
        preds,keys=self.parse(texts,'write');ans=[]
        for line,(i,j,r,s),key in zip(texts,preds,keys):
            e=mentions(line)
            ans.append((e[i] if i<len(e) else '?',r if self.variant=='ptrGlobal' else key[0],e[j] if j<len(e) else '?',s))
        return ans
    def ask(self,texts):
        preds,keys=self.parse(texts,'ask');ans=[]
        for line,row,key in zip(texts,preds,keys):
            if self.variant=='ptrGlobal':
                p=row[:3]+[3];key=p[:p.index(3)]
            if row[5] and self.variant!='ptrForward':key=key[::-1]
            ans.append((mentions(line)[0],tuple(key),row[3],row[4]))
        return ans
def fit(key,seed,lr,steps,n):
    _,voc=data(n);stats={};models={}
    reg=variants[key]
    for task in ('write','ask'):
        start=perf_counter()
        x,y,z=tagged(task,n,reg,voc)
        t.manual_seed(seed+int(task=='ask'));m=TagNet(len(voc)+2,'cnn',task,True);opt=Adam(m,lr)
        losses=[]
        for _,ids in zip(range(steps),batches(n,steps,303)):
            h,tags=m(x[ids]);Y=y[ids]
            loss=sum(F.cross_entropy(b,Y[:,j]) for j,b in enumerate(h))
            tagloss=F.cross_entropy(tags.transpose(1,2),z[ids],reduction='none')
            weights=((z[ids]>0)*5+1)*(x[ids]!=0)
            loss=loss+2*(weights*tagloss).sum()/weights.sum()
            m.zero_grad(set_to_none=True);loss.backward();opt.step();losses.append(loss.item())
        m.eval();models[task]=m
        stats[task]=dict(sec=perf_counter()-start,params=sum(z.numel() for z in m.parameters()),loss=losses)
    return Pointer(models,voc,key),stats
