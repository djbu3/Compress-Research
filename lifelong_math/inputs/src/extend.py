"""Fill only missing CE logits for matched-budget controls and vector-free shortlist."""
from neural import *
def extend(job,arms):
    t0=now();model=load('ce')
    for path in sorted(Path('jobs',job).glob('*.json')):
        d,p,digest=prep(path);qs=d['qs']
        assert read(p/'ce.json')['digest']==digest
        report=p/'ext.json'
        if report.exists() and read(report)['digest']==digest:continue
        scores=dict(np.load(p/'ce.npz'));mini=dict(np.load(p/'mini.npz'));out={};cost={}
        for arm in arms:
            x=d['arms'][arm]['records'];n=len(x);A=arm+'__'
            g=groups(x,'pair');pairs=[visible(x,f,'pair') for f in g]
            den=mini['Q']@mini[A+'one'].astype('f').T;pd=mini['Q']@mini[A+'pair'].astype('f').T
            lex=lexical(invindex(x),qs);hy=norm(den)+norm(lex)
            cand=order(hy)[:,:96];top=order(pd)[:,:96];ltop=order(lexical(invindex(pairs),qs))[:,:32]
            out[A+'wide']=cand.astype('i2');out[A+'ptop']=top.astype('i2');out[A+'ltop']=ltop.astype('i2')
            anchor=scores[A+'lex'];adj=[[] for _ in x]
            for e,f in enumerate(g):
                for i in f:adj[i].append(e)
            need=[sorted(set(list(a)+list(b)+[e for i in row for e in adj[i]])) for a,b,row in zip(top,ltop,anchor)]
            for kind,data,rows in [('one',x,cand),('pair',pairs,need)]:
                key=A+kind;before=scores[key]
                idx=[(j,i) for j,row in enumerate(rows) for i in row if before[j,i]<-1000]
                if idx:
                    r,cost[key]=forward(model,[(qs[j],data[i]) for j,i in idx],True)
                    for (j,i),v in zip(idx,r[:,0]):before[j,i]=v
                out[key]=before
            log(path.stem,arm,now()-t0)
        npfile(p/'ext.npz',**out);emit(report,dict(digest=digest,stats=cost))
    log('WALL',now()-t0)
if __name__=='__main__':extend(sys.argv[1],sys.argv[2].split(','))
