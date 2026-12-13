"""Text-only rankers and controls, usable on arbitrary paragraph lists. No evaluator imports."""
import numpy as np,re
from collections import Counter
STOP=set('the as did of what does where do was by on which and at is an a i to for in it'.split())
def words(t):return re.findall('[a-z]+|[0-9]+',t.lower())
def pos(v):return np.argsort(-v,kind='stable')
def unit(v):return v/(max(1e-10,v.max()))
def cosine(A,v):
    return (A@v)/(np.linalg.norm(A,axis=1)*max(1e-12,np.linalg.norm(v))+1e-10)
def token(q,mode):
    a=[w for w in words(q) if w not in STOP]
    if mode=='stem':return [re.sub(r'(ing|ed|es|s)$','',w) if len(w)>4 else w for w in a]
    if mode=='trigram':return [w[j:j+3] for w in a for j in range(max(1,len(w)-2))]
    if mode=='bigram':return a+[' '.join(u) for u in zip(a,a[1:])]
    return a
def altmatch(docs,text,mode):
    terms=Counter(token(text,mode))
    w=[]
    for d in docs:
        z=Counter(token(d,mode));w.append(sum(min(z[k],r) for k,r in terms.items())/max(1,sum(z.values()))**.5)
    return np.array(w)
def lexical(key,q,v,I,text):
    keep=np.array([t not in STOP for t in I.vocab]);a=q*keep;z=I.bm@a
    if key=='stoponly':return pos(I.bm@(q*~keep))
    if key=='content':return pos(z)
    if key in ('trigram','stem','bigram'):
        return pos(unit(z)+unit(altmatch(I.docs,text,key)))
    if key=='idfpower':return pos(I.bm@(a*I.idf))
    if key=='unitidf':return pos(I.bm@(a/I.idf))
    if key=='shortlex':return pos(z/I.c)
    if key=='lengthbias':return pos(z*I.c)
    if key=='tailprior':return pos(z+np.linspace(0,1e-4,I.n))
    if key=='fullstamp':
        dates=re.findall(r'\d{4}-\d\d-\d\d',text)
        return pos(unit(z)+.85*np.array([sum(t in d for t in dates) for d in I.docs]))
    if key in ('numerals','dateless'):
        return pos(I.bm@(a*np.array([not w.isnumeric() or (key=='numerals' and I.df[i]<.35*I.n) for w,i in I.vocab.items()])))
    if key in ('nouncase','subjectonly'):
        named=set(re.findall(r'\b[A-Z][a-z]+\b',text));w=np.array([len(named.intersection(re.findall(r'\b[A-Z][a-z]+\b',t))) for t in I.docs])
        return pos(unit(z)+w if key=='nouncase' else w)
    if key in ('bmcos','rrf'):
        w=I.dv@(a*I.idf)
        if key=='bmcos':return pos(unit(z)+unit(w))
        return pos(1/(10+np.argsort(pos(z)))+1/(10+np.argsort(pos(w))))
    if key=='heading':
        w=[u for u in words(text) if u not in STOP]
        return pos(I.bm@(a*np.array([1/(1+w.index(t)) if t in w else 0 for t in I.vocab])))
    if key in ('complement','termshare'):
        sal=a.copy();sel=[]
        for _ in range(min(10,I.n)):
            x=unit(I.bm@sal)+.35*unit(z);x[sel]=-1;i=x.argmax();sel.append(i)
            if key=='complement' and len(sel)>1:break
            sal[I.tf[i]>0]*=0 if key=='complement' else .25
        return np.array(list(dict.fromkeys(sel+list(pos(z)))))
    raise KeyError(key)
