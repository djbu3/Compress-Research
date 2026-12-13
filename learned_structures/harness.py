"""Frozen model restoration and additional assessment views. No fitting to evaluation data."""
import train,policy,learn,pointer
from scorer import *
import numpy as np, torch as t,re
from cases import literal,getworld
from dataclasses import replace
class Nearest:
    """Training-side surface templates. Nearest Hamming template with labeled trigger positions as wildcards."""
    def __init__(self,copy=True):
        self.copy=copy;self.tasks={};self.nbytes=0
        self.voc=train.data()[1]
        for task,(rows,_) in learn.build('orient',768).items():
            X,Y=train.tensor(rows,self.voc);tg=pointer.targets(rows,task)
            A=X.numpy().astype('int16')
            tags=np.array([r+[0]*(A.shape[1]-len(r)) for r in tg],dtype='uint8')
            A[(tags==1)|(tags==2)]=-1
            B=Y.numpy().astype('int8')
            self.tasks[task]=A,B,tags
            self.nbytes+=A.nbytes+B.nbytes+tags.nbytes
    def find(self,line,task):
        A,B,tags=self.tasks[task]
        v=policy.tokens(line)
        x=np.asarray([self.voc.get(u,1) for u in v[:A.shape[1]]]+[0]*max(0,A.shape[1]-len(v)))
        loss=((A!=x)&((A!=-1)|(x==0))).sum(1)
        i=int(np.argmin(loss))
        keys=[(v[j] if j<len(v) else '?') if self.copy and k!=3 else int(k)-1 for j,k in enumerate(tags[i]) if k]
        return policy.mentions(line),B[i].tolist(),keys
    def write(self,texts):
        out=[]
        for line in texts:
            m,(i,j,_,s),keys=self.find(line,'write')
            out.append((m[i] if i<len(m) else '?',keys[0],m[j] if j<len(m) else '?',s))
        return out
    def ask(self,texts):
        out=[]
        for line in texts:
            m,r,keys=self.find(line,'ask')
            out.append((m[0],tuple(keys[::-1] if r[5] else keys),r[3],r[4]))
        return out
def loadnet(key,seed=17,lr=.012):
    if key=='oracle':return None
    if key=='hand':return policy.Rules()
    if key in ('near','nearClass'):return Nearest(key=='near')
    archs=['cnn','transformer','linear']
    file=Path('models')/((key if key in archs else 'rep_'+key)+f'_{seed}_{lr}.pt')
    if not file.exists():file=Path('models')/f'dev_{key}_{seed}_{lr}.pt'
    obj=t.load(file,weights_only=True,map_location='cpu')
    voc=obj['voc'];models={}
    for task,weights in obj['models'].items():
        n=len(voc)+2
        if key in archs:m=train.Slot(n,key,task)
        elif key.startswith('ptr'):m=pointer.TagNet(n,'cnn',task,True)
        else:m=learn.PathNet(n,'cnn',task,key in learn.ORIENT)
        m.load_state_dict(weights);m.eval();models[task]=m
    if key in archs:return train.Agent(models,voc)
    return (pointer.Pointer if key.startswith('ptr') else learn.Directed)(models,voc,key)
def iscopy(key):return key=='near' or (key.startswith('ptr') and pointer.selected(key))
def newedge(w):
    # Flip the endpoint of ONE latest assignment. Restrict to questions that actually traverse it.
    obs,gold,q=w
    counts=Counter(f for z in q[:20] for f in z[5] if z[3]==1)
    edge=max(counts,key=counts.get)
    a,r,b,t,s=edge
    invalid={a,b}|{z[2] for g in gold for z in g if z[0]==a and z[1]==r}
    pool=sorted({z[0] for g in gold for z in g}-invalid)
    for d in pool:
        e=(a,r,d,t,s)
        gt=tuple(tuple(e if f==edge else f for f in g) for g in gold)
        text=[];ok=True
        for (ts,lines),g in zip(obs,gold):
            for x,f in zip(lines,g):
                if f==edge and d in policy.mentions(x):ok=False
            text.append((ts,tuple(re.sub('@'+b+r'\b','@'+d,x) if f==edge else x for x,f in zip(lines,g))))
        if ok:break
    assert ok and all(len(set(p))==len(p) for p in [(edge,e)])
    qa=[(x,a0,h,m,st,synth.trace(list(chain.from_iterable(gt)),a0,h,m,st),tag) for x,a0,h,m,st,path,tag in q]
    return text,gt,qa
def composition(w,c):
    obs,gold,q=w
    edges=list(chain.from_iterable(gold))
    for a in sorted({z[0] for z in edges}):
        for seq in ((0,1,0),(1,0,1)):
            path=synth.trace(edges,a,seq,0)
            if len(set(path))!=3:continue
            for f in [0,1]:
                x=synth.question(a,seq,0,0,f,c.vocab,c.form)
                yield x,a,seq,0,0,path,'novel' if not seq[0] else 'seen'
def extended(k,w,keys):
    return literal(w,keys) if iscopy(k) else w
def diagnose(a,k,i,base='id'):
    seed,c=synth.split(base,i)
    w=synth.world(seed,c)
    keys=synth.LEX[c.vocab]
    w1=synth.world(seed,replace(c,form=1))
    view={'standard':w,'writer':(w1[0],w[1],w[2]),'question':(w[0],w[1],w1[2]),'counter':newedge(w)}
    extra=list(composition(w,c))
    view['composition']=w[0],w[1],list(w[2])+extra
    rs={tag:measure(k,extended(k,u,keys),a,a) for tag,u in view.items()}
    paired=[(p,z) for p,z in zip(rs['standard']['items'][:20],rs['counter']['items'][:20]) if p['expected']!=z['expected']]
    assert len(paired)>0
    return dict(seed=seed,key=k,**{z:rs[z]['scores']['exact'] for z in ['standard','writer','question']},
                affected=len(paired),both=mean(p['exact']*z['exact'] for p,z in paired),changed=mean(p['got']!=z['got'] for p,z in paired),
                **{tag:avg([r['exact'] for r in rs['composition']['items'] if r['cat']==tag]) for tag in ('novel','seen')},traces=rs)
