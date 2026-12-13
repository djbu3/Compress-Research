"""Text in, slots out. No grammar, graph code, query labels or simulator dependencies."""
import torch as t,torch.nn as nn,torch.nn.functional as F
from policy import tokens,mentions
W=(3,3,3,3)
Q=(4,4,4,2,3)
def encode(lines,voc):
    seq=[tokens(x) for x in lines]
    L=max(map(len,seq))
    return t.tensor([[voc.get(w,1) for w in s]+[0]*(L-len(s)) for s in seq]),seq
class Slot(nn.Module):
    def __init__(self,n,arch,task,width=24):
        super().__init__();self.arch=arch;self.task=task
        self.sizes=W if task=='write' else Q
        self.n=n;self.d=width;out=sum(self.sizes)
        if arch=='linear':
            self.head=nn.Linear(n,out)
            return
        self.emb=nn.Embedding(n,width,padding_idx=0)
        if arch=='cnn':
            self.enc=nn.Sequential(nn.Conv1d(width,width,3,padding=1),nn.GELU(),nn.Conv1d(width,width,3,padding=1),nn.GELU())
        elif arch=='transformer':
            self.pos=nn.Parameter(t.randn(96,width)*.3)
            self.enc=nn.TransformerEncoderLayer(width,3,dim_feedforward=width*2,dropout=0,batch_first=True,activation='gelu')
        else:raise ValueError(arch)
        self.head=nn.Linear(width,out)
    def rep(self,x):
        mask=x==0
        z=self.emb(x)
        if self.arch=='cnn':
            z=self.enc[:2](z.transpose(1,2)).masked_fill(mask[:,None,:],0)
            z=self.enc[2:](z).transpose(1,2)
        else:
            ii=t.arange(x.shape[1])%self.pos.shape[0]
            z=self.enc(z+self.pos[ii],src_key_padding_mask=mask)
        return z.masked_fill(mask.unsqueeze(2),-1e4)
    def forward(self,x):
        if self.arch=='linear':
            bag=F.one_hot(x,self.n).float().sum(1);bag[:,0]=0
            return self.head(F.normalize(bag)).split(self.sizes,1)
        return self.head(self.rep(x).amax(1)).split(self.sizes,1)
class Agent:
    def __init__(self,models,voc):self.models=models;self.voc=voc
    @t.no_grad()
    def outputs(self,texts,task):
        x,_=encode(texts,self.voc)
        return t.stack([d.argmax(1) for d in self.models[task](x)],1).tolist()
    def write(self,texts):
        preds=self.outputs(texts,'write');ans=[]
        for line,(i,j,r,s) in zip(texts,preds):
            m=mentions(line)
            # Only emit bound mentions. Explicit unknown marker for malformed predictions.
            ans.append((m[i] if i<len(m) else '?',r,m[j] if j<len(m) else '?',s))
        return ans
    def ask(self,texts):
        pred=self.outputs(texts,'ask');out=[]
        for line,row in zip(texts,pred):
            a=mentions(line)[0];p=row[:3]+[3]
            out.append((a,tuple(p[:p.index(3)]),row[3],row[4]))
        return out
