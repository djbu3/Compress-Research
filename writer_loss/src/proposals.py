"""Query-free estimate of proposed fact omission. Cannot establish proposal grounding."""
from risk import *
def vector5(prop,ctx,allv):
    a=tok(prop);n=max(1,len(a));b=[len(a&c)/n for c in ctx]
    return dict(pre=[len(a),len(a-allv)/n,max(b,default=0),float(a<=allv),sum(j>0 for j in b)],post=[],count=len(a-allv))
def rows(s,lines):
    ctx=[tok(untimed(v)) for v in s['event']]
    union=set().union(*ctx)
    return [vector5(v,ctx,union) for v in lines]
def proposed(s):
    return rows(s,[untimed(v) for v in s['atom']])
def train():
    from learn import syn,labels
    def graph(k):
        lab=labels(k,'fact');g=[]
        for s in syn(k):
            v=rows(s,[t['text'] for t in s['facts']])
            g.extend(dict(u,y=int(lab[s['id'],i]['y']=='M'),id=s['id'],i=i) for i,u in enumerate(v))
        return g
    m=fit(graph('seed'));emit('models/Prop.json',m)
    from metrics import quality,readlab
    t=graph('transfer')
    a,b=readlab('graph_a'),readlab('graph_b')
    gold={q:int(a[i]!='E') for i,q in enumerate([(s['id'],i) for s in read('audit/graph.json') for i in range(len(s['claims']))]) if (a[i]=='E')==(b[i]=='E')}
    scores=[]
    def add(key,rows,prob=True):
        r=quality(rows)
        if not prob:
            for k in ['brier','logloss','mean']:r[k]=''
        scores.append(dict(key=key,**r))
    for mode,p in [('count',[r['count'] for r in t]),('prob',predict(t,m))]:
        z=[dict(p=u,y=r['y']) for u,r in zip(p,t)]
        add(mode+'-all',z,mode=='prob')
        add(mode+'-agreed',[dict(w,y=gold[r['id'],r['i']]) for w,r in zip(z,t) if (r['id'],r['i']) in gold],mode=='prob')
    v={u['id']:u for u in read('data/real.json')}
    d=[proposed(v[r['id']])[r['i']] for r in read('audit/atom.json')]
    for mode,p in [('count',[r['count'] for r in d]),('prob',predict(d,m))]:
        a=readlab('atom')
        z=[dict(p=u,y=int(k=='M')) for u,k in zip(p,a)]
        add(mode+'-real',z,mode=='prob');add(mode+'-grounded',[u for u,k in zip(z,a) if k!='N'],mode=='prob')
        if mode=='prob':table('audit/prop_scores.csv',[dict(**u,label=k) for u,k in zip(z,a)])
    table('tables/proposals.csv',scores)
if __name__=='__main__':train()
