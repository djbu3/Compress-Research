"""Rebuild all indexes online from decoded packets. No answers, labels or original histories."""
from memory import *
import hashlib,os
def words(s):return re.findall('[a-z0-9]+',s.lower())
def bm(xs,q):
    C=[Counter(words(x)) for x in xs];L=[sum(x.values()) for x in C]
    a=max(1,avg(L) or 0);n=len(xs);b=np.zeros(n)
    for t in dict.fromkeys(words(q)):
        df=sum(x[t]>0 for x in C)
        if df:
            b+=[math.log(1+(n-df+.5)/(df+.5))*2.5*x[t]/(x[t]+1.5*(.25+.75*l/a)) for x,l in zip(C,L)]
    return b
def rank(v):return np.argsort(-np.array(v),kind='stable').tolist()
def dedup(seq):return list(dict.fromkeys(seq))
def text(xs):return '\n'.join(xs)
def pack_context(xs,ids,B,stop=False):
    used=[];out=[]
    for j in ids:
        if j in used:continue
        s=xs[j]
        if cost((s+'\n').encode())+sum(cost((t+'\n').encode()) for t in out)>B:
            if stop:break
            continue
        out.append(s);used.append(j)
    value=text(xs[j] for j in sorted(used))
    while cost(value.encode())>B:used.pop();value=text(xs[j] for j in sorted(used))
    return value,used
def pairs(xs):
    return [[j,j+1] for j in range(len(xs)-1)] if len(xs)>1 else ([[0]] if xs else [])
class Encoder:
    def __init__(self):
        import torch
        from transformers import AutoModelForSequenceClassification,AutoTokenizer
        self.torch=torch;torch.set_num_threads(2)
        d=Path(os.getenv('CE',Path.home()/'.cache/study10'))
        self.tokenizer=AutoTokenizer.from_pretrained(d,local_files_only=True)
        self.net=AutoModelForSequenceClassification.from_pretrained(d,local_files_only=True).eval()
        self.score('test',['warmup'])
    def score(self,q,x):
        if not x:return [],0
        z=self.tokenizer([q]*len(x),x,padding=True,truncation=True,max_length=512,return_tensors='pt')
        with self.torch.inference_mode():return self.net(**z).logits[:,0].tolist(),int(z.attention_mask.sum())
def retrieval(xs,q,ce):
    t=now()
    bare=[re.sub(r'\[[0-9 ,]+\] *','',x) for x in xs]
    groups=pairs(xs);docs=[text(bare[j] for j in a) for a in groups]
    scores=bm(docs,q);lex=rank(scores);bm_us=1e6*(now()-t)
    shortlist=lex[:32];t=now();v,n=ce.score(q,[docs[i] for i in shortlist]);ce_us=1e6*(now()-t)
    rerank=[shortlist[j] for j in rank(v)]+lex[32:]
    def order(ids):return dedup(j for i in ids for j in groups[i])
    return dict(bm=order(lex),ce=order(rerank),bm_us=bm_us,ce_us=ce_us,ce_n=len(v),ce_tokens=n,logits=v,shortlist=shortlist)
def route(d,q,r,kind):
    # Query->versions or events->cited turns. Reciprocal rank, plus recent context for underspecified references.
    raw=d['raw'];n=len(raw);score=np.zeros(n)
    for j,i in enumerate(r['raw']['ce']):score[i]+=1/(3+j)
    for j,i in enumerate(r[kind]['ce'][:6]):
        for a in refs(d[kind][i]):
            if 0<=a<n:score[a]+=1/(3+j)
    for i in range(max(n-4,0),n):score[i]+=1/(n-i+2)
    return rank(score)
def contexts(d,q,r):
    raw=d['raw'];n=len(raw)
    # Each row specifies method, required packet, emitted context. No QA, evaluator or source outside packet.
    out={}
    for k,m in [('raw','raw'),('atom','atom'),('event','event'),('versions','factor'),('atomv','factor'),('graph','factor')]:
        out[k]=(m,text(d[k]))
    out['unified']=('joint',text(raw)+'\nVersion history\n'+text(d['versions']))
    B=192
    for k in ['raw','event','atom']:
        out[k+'_ce']=(k,pack_context(d[k],r[k]['ce'],B)[0])
    out['raw_bm']=('raw',pack_context(raw,r['raw']['bm'],B)[0])
    for k,m,label in [('versions','joint','route'),('event','event_source','event_route')]:
        out[label]=(m,pack_context(raw,route(d,q,r,k),B)[0])
    out['recent']=('raw',pack_context(raw,reversed(range(n)),B)[0])
    out['source_recent_ce']=('raw',pack_context(raw,sorted(range(n),key=lambda i:-(1/(3+r['raw']['ce'].index(i))+(1/(n-i+2) if i>=n-4 else 0))),B)[0])
    return out
def unique(s):return hashlib.sha256(s.encode()).hexdigest()[:22]
