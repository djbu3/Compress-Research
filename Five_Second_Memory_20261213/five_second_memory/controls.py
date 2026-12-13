"""Transparent stronger controls. Parameters tuned only using two calibration histories."""
from rank import *
from itertools import product
def schema_plus(text,I,v):
    # explicitly hand-written dev paraphrase grammar, including apostrophe direction.
    text=text.lower()
    repl={'adviser':'mentor','collaborator':'partner'}
    terms=[repl.get(t,t) for t in words(text)]
    roles=[t for t in terms if t in ('mentor','partner')]
    if "'s " in text:roles=roles[::-1]
    fields=[k for k in terms if k in set(t.lower() for t in I.by)]
    a=' '.join(fields+roles+re.findall(r'\d{4}-\d\d-\d\d',text))
    S=set(terms)
    for cues,key in [('club group','club'),('objects contribution bring','bring'),('animal collar pet','pet'),('dinner picnic cook','ingredient'),('interest present gift','gift'),('commute ride work','commute'),('rule exclude table','rule visit'),('considering contemplating consideration','considering visit'),('visit reach go','visit')]:
        if S.intersection(cues.split()):a+=' '+key;break
    return symbolic(a,I,v)
def clean(q,I):
    return q*np.array([w not in 'the as did of what does where do was by on which and at is an a i to for in it'.split() for w in I.vocab])
def evaluate(key,q,v,I,text):
    if key=='grammar':return schema_plus(text,I,v)
    if key in BASE:return baseline(key,q,v,I,text)
    if key=='schema':return symbolic(text,I,v)
    if key.startswith('bm_'):
        _,k,b=key.split('_');return ix(q@I.weight(float(k),float(b)).T)
    if key.startswith('ppr_'):
        _,r,K=key.split('_');return ix(pagerank(v,I.links if K=='D' else I.jump,float(r)))
    if key.startswith('mmr_'):
        lam=float(key.split('_')[1]);s=scale(v);sel=[];m=np.zeros(I.n)
        for j in range(12):
            z=lam*s-(1-lam)*m;z[sel]=-1e9;i=int(z.argmax());sel.append(i);m=np.maximum(m,I.dv@I.dv[i])
        return np.array(list(dict.fromkeys(sel+ix(v).tolist())))
    if key.startswith('neighbor_'):return expand(v,I.forward,int(key.split('_')[1]))
    if key.startswith('prf_'):
        _,n,w=key.split('_');return ix(scale(v)+float(w)*I.dv@I.dv[ix(v)[:int(n)]].mean(0))
    if key=='content':return ix(clean(q,I)@I.bm.T)
    if key=='cosine':return ix(norm(I.tf)@q)
    if key=='date':
        days=re.findall(r'\d{4}-\d\d-\d\d',text)
        return ix(scale(v)+.8*np.isin(I.when,days))
    raise ValueError(key)
grid={'bm25':['bm25','content','date']+[f'bm_{k}_{b}' for k,b in product((.5,2.),(0.,1.))],
'ppr':['ppr','direct']+[f'ppr_{r}_{g}' for r,g in product((.1,.8),('D','U'))],
'mmr':['mmr']+[f'mmr_{r}' for r in [.35,.5,.85,.95]],
'neighbor':['neighbor','neighbor_2','neighbor_3','neighbor_4'],
'prf':['prf']+[f'prf_{n}_{w}' for n,w in product((1,5),(.2,.8))],
'static':['tfidf','cosine','knap','cover','pair','lookup']}
