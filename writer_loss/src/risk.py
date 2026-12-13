"""Frozen source/draft features and regularized binary risk estimation.
No access to benchmark questions or reference facts. Supplied training labels only."""
from common import *
import memory
from functools import lru_cache
DATE=r'january february march april may june july august september october november december monday tuesday wednesday thursday friday saturday sunday today tomorrow yesterday recently week month year ago since before after later last next weekend first birthday tonight'
ROLE=r'son wife husband sister brother daughter mom mum mother dad father parent child baby friend cousin partner girlfriend boyfriend neighbor classmate coworker aunt roommate uncle family teammate teacher mentor kids grandpa grandma spouse'
NUMBER=r'one two three four five six seven eight nine ten eleven twelve hundred thousand few both'
MOD=r'wish might plan hoping hoped hope would want intend planning probably considering think maybe looking could dream should will'
NEG=r'no never not without refused stopped cannot instead canceled cancelled denied until actually correction'
PRON=r'i me my mine we our ours'
STOP=set('the and that what this there these did was have you how has will a to it can also do of some be been for are like about all had just is would they he she your really with sounds great know amazing yeah good awesome thats cool fun thanks nice wow very his her them its'.split()+PRON.split())
def catw(v):return set(v.split())|{k+'s' for k in v.split()}
SETS=list(map(catw,[DATE,ROLE,NUMBER,MOD,NEG,PRON]))
def untimed(x):return memory.DATE.match(x)[2].strip()
def price(x):return memory.tokens(memory.DATE.match(x)[2]+'\n')
def tok(x):return {w for w in words(x) if w not in STOP and (len(w)>2 or w.isdigit())}
def features(s,mode='raw'):
    lines=s[mode];raw=mode=='raw'
    texts=[t['text'] for t in s['turns']] if raw else [untimed(x) for x in lines]
    assert len(texts)==len(lines)
    N=len(lines)
    rep=[untimed(x) for x in s['event']]
    ctx=[tok(t) for t in rep];used=set().union(*ctx)
    allwords=set().union(*(set(words(t)) for t in rep))
    doc=[tok(t) for t in texts];hist=collections.Counter(w for u in doc for w in u)
    res=[]
    for i,(l,t,u) in enumerate(zip(lines,texts,doc)):
        w=words(t);ws=set(w);n=len(w);c=price(l);low=t.lower()
        proper={v.lower() for v in re.findall(r'\b[A-Z][a-zA-Z]{2,}\b',t[1:])}
        proper-=set(r['speaker'].lower() for r in s['turns'])
        numbers=set(re.findall('[0-9]+',t));slots=[ws&g for g in SETS]+[proper,numbers]
        visible=[len(z-allwords) for z in slots]
        first=bool(slots[5]);question=int('?' in t)
        pos=i/max(1,N-1);a=u-used
        one=sum(hist[v]==1 for v in u)
        sim=max((len(u&z)/max(1,len(u|z)) for z in ctx),default=0.)
        cov=max((len(u&z)/max(1,len(u)) for z in ctx),default=0.)
        pre=[math.log1p(c),math.log1p(n),pos,pos**2,int(i==0),int(i+1==N),math.log1p(N),len(u),len(ws)/max(n,1),one,one/max(len(u),1),question,int(t.strip().endswith('?')),first,first*question,
             sum(t.count(v) for v in '.!?'),t.count(','),int('!' in t),int('but' in ws),int("n't" in low),int(bool(ws&{'it','this','that','they','he','she'})),len(u & doc[i-1]) if i else 0,int(bool(ws & {'congrats','great','nice','thanks','cool','good','wow','awesome','sounds'}))]
        pre += [min(3,len(z)) for z in slots]
        pre += [int(bool(z)) for z in slots[:5]+slots[6:]]
        post=[len(a),len(a)/max(1,len(u)),len(u)-len(a),sim,cov,int(not a),len(rep)/max(N,1),first*len(a),question*len(a),sum((1/hist[v]) for v in a)]
        post+=visible[:5]+visible[6:]
        # Rule protects missing discriminating slots, then explicit first-person context.
        slotmiss=sum(min(2,visible[j])*weight for j,weight in enumerate([2,2,1.5,1.25,1.25,0,1.5,2.5]))
        cues=slotmiss+(.6*first+.18*min(len(a),5))*(.45 if question else 1)
        res.append(dict(i=i,pre=pre,post=post,cost=c,E1=cues,novel=len(a)/max(1,len(u))**.45,short=1/(c+1),shuffle=int(sha('rand91/'+l)[:10],16)/2**40))
    return res
def vector(r,pre):return r['pre']+([] if pre else r['post'])
def matrix(rows,pre):return np.array([vector(r,pre) for r in rows],float)
def sigmoid(z):return 1/(1+np.exp(-np.clip(z,-32,32)))
def fit(a,b=None,pre=False):
    X=matrix(a+(b or []),pre);y=np.array([r['y'] for r in a+(b or [])])
    w=np.ones(len(X))
    if b:w[:len(a)]=2/3;w[len(a):]=len(a)/(3*len(b))
    mu=np.average(X,0,w);sd=np.maximum(.1,np.sqrt(np.average((X-mu)**2,0,w)))
    X=np.c_[np.ones(len(X)),(X-mu)/sd]
    beta=np.zeros(X.shape[1]);ridge=np.diag([0.]+[5.]*(X.shape[1]-1))
    for j in range(50):
        p=sigmoid(X@beta);g=X.T@(w*(p-y))+ridge@beta
        step=np.linalg.solve((X.T*(w*p*(1-p)))@X+ridge,g)
        beta-=step
        if np.max(abs(step))<1e-8:break
    assert np.isfinite(beta).all()
    return dict(mu=mu.tolist(),std=sd.tolist(),beta=beta.tolist(),pre=pre,n=len(y),iter=j+1)
def predict(rows,m):
    if not rows:return np.array([])
    x=matrix(rows,m['pre']);return sigmoid(((x-m['mu'])/m['std'])@m['beta'][1:]+m['beta'][0])
