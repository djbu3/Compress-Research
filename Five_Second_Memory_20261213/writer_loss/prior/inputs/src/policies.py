"""Pure ranking functions. Features depend only on deployed records, and question text or frozen model scores."""
from spans import *
def spread(x,mat,factor=.65,mode='max'):
    l,r=neighbors(x,mat)
    return mat+factor*(np.maximum(l,r) if mode=='max' else l if mode=='forward' else r)
def flatten(rows,gs,n):
    result=np.empty((len(rows),n),np.int32)
    for j,r in enumerate(rows):
        z=dict.fromkeys(i for k in r for i in gs[k])
        assert len(z)==n
        result[j]=list(z)
    return result
def pairmax(x,mat):
    gs=groups(x,'pair')
    out=np.full((len(mat),len(x)),-1e4,'f')
    for i,g in enumerate(gs):
        for j in g:out[:,j]=np.maximum(out[:,j],mat[:,i])
    return out
def joint(x,s,p,weight=.5):
    # Protect the best independent targets and promote both endpoints of a high-scoring edge.
    return (1-weight)*norm(s)+weight*norm(pairmax(x,p))
def fused(x,qs,den,bm):
    d=order(den)[:,:60];b=order(bm)[:,:60]
    out=np.full_like(den,-1e4)
    for i,q in enumerate(qs):
        ids=sorted(set(d[i])|set(b[i]))
        mm=lambda v:(v-v.min())/(v.max()-v.min()+1e-7)
        row=.70*mm(den[i,ids])+.30*mm(bm[i,ids]);q=q.lower()
        for t,k in enumerate(ids):
            y=x[k].lower();match=re.match(r'^\d+ ([a-z]+),? (\d+)[ :]\s*([a-z]+)',y)
            if match:
                month,year,person=match.groups()
                row[t]+=.05*(year in q)+.08*(month in q)+.10*(person in words(q))
        out[i,ids]=row
    return out
def force(x,mat,mode='both'):
    d=dates(x)
    gs=[]
    for i in range(len(x)):
        gs.append(tuple([i]+[j for j in (i-1,i+1) if 0<=j<len(x) and d[j]==d[i] and (mode=='both' or (mode=='before')==(j<i))]))
    return flatten(order(mat),gs,len(x))
def dycp(x,mat,official):
    gs=groups(x,'block');allseq=[];limits=[]
    for row in mat:
        spans=official(row)
        indices=[v for a,b in sorted(spans) for j in range(a,b+1) for v in gs[j]]
        limits.append(len(indices));allseq.append(indices+sorted(set(range(len(x)))-set(indices)))
    return np.asarray(allseq),limits
def quant(doc,bits):
    if bits==1:
        packed=np.packbits(doc>0,axis=1);out=(np.unpackbits(packed,axis=1).astype('f')*2-1)/math.sqrt(doc.shape[1])
        return out,packed.tobytes()
    if bits==16:return doc.astype('f'),doc.astype('<f2').tobytes()
    scale=(np.abs(doc.astype('f')).max(1)/((1<<(bits-1))-1)).astype('<f2')
    z=np.rint(doc.astype('f')/scale[:,None]).clip(-(2**(bits-1)-1),2**(bits-1)-1).astype('i1')
    b=z.tobytes() if bits==8 else ((z[:,::2]+8)*16+(z[:,1::2]+8)).astype('u1').tobytes()
    return scale[:,None].astype('f')*z,b+scale.tobytes()
def shortlist(score,idx,tail):
    y=np.full_like(tail,-1e4)+tail*.01
    a=np.arange(len(idx))[:,None]
    assert (score[a,idx]>-1e3).all()
    y[a,idx]=score[a,idx]
    return y
def exchange(x,alone,pair_scores,cand,priors,kind,coef=.52):
    # Attribute an exchange's advantage to the weaker member only as far as the pair adds evidence.
    peers=[[] for _ in x]
    for e,g in enumerate(groups(x,'pair')):
        if len(g)==2:
            a,b=g;peers[a].append((b,e));peers[b].append((a,e))
    out=shortlist(alone,cand,priors)
    for j,ii in enumerate(cand):
        for i in ii:
            p=alone[j,i]
            for other,e in peers[i]:
                v=pair_scores[j,e];assert v>-1000
                if kind=='transfer':score=p-.7+coef*min(6,max(-4,v-p))
                elif kind=='directed':score=p-(.45 if other>i else 1.7)+coef*min(6,max(-4,v-p))
                elif kind=='max':score=v
                elif kind=='lift':score=v-1.5-min(4,max(0.,p-v))
                else:raise ValueError(kind)
                out[j,other]=max(out[j,other],score)
    return out
