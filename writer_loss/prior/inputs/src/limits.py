"""Reuse static, identical visible passage vectors in a new retrieval context. Only current text contributes to BM25 and the query path."""
from neural import *
def caps():
    start=now();model=load('ce')
    for path in sorted(Path('jobs/limit').glob('*.json')):
        d,p,digest=prep(path);report=p/'limit.json';qs=d['qs']
        if report.exists() and read(report)['digest']==digest:continue
        h=path.stem;v=Path('emb/test',h);base=read(f'jobs/test/{h}.json')['arms']
        mini=dict(np.load(v/'mini.npz'));e5=dict(np.load(v/'e5.npz'));cc=dict(np.load(v/'ce.npz'))
        save={};keys={'Q':mini['Q']};others={'Q':e5['Q']};missing={};lookup={};seen=0
        for m,row in d['arms'].items():
            x=row['records'];b=m.split('_')[0];a=b if b=='raw' else b+'_all' if b in ('atom','event') else m
            sub={r:i for i,r in enumerate(base[a]['records'])}
            idx=[sub[t] for t in x];key=m+'__one';src=a+'__one'
            keys[key]=mini[src][idx];others[key]=e5[src][idx]
            z=keys['Q']@keys[key].astype('f').T;l=lexical(invindex(x),qs)
            for policy,s in [('hy',norm(z)+norm(l)),('lex',l)]:
                pool=order(s)[:,:32];save[m+'__'+policy]=pool.astype('i2')
                for j,r in enumerate(pool):
                    for i in r:
                        t=(j,x[i]);seen+=1
                        if t in lookup:continue
                        if src in cc and cc[src][j,idx[i]]>-1000:lookup[t]=cc[src][j,idx[i]]
                        else:missing[t]=1
        more=[t for t in missing if t not in lookup]
        y,cost=forward(model,[(qs[j],t) for j,t in more],True)
        for t,k in zip(more,y[:,0]):lookup[t]=k
        for m,row in d['arms'].items():
            x=row['records'];mat=np.full((len(qs),len(x)),-1e4,'f')
            for policy in ['hy','lex']:
                for j,r in enumerate(save[m+'__'+policy]):
                    for i in r:mat[j,i]=lookup[(j,x[i])]
            save[m+'__one']=mat
        for name,z in [('mini',keys),('e5',others),('limit',save)]:
            npfile(p/(name+'.npz'),**z)
            emit(p/(name+'.json'),dict(digest=digest,stats={'missing':cost} if name=='limit' else {},requests=seen,unique=len(lookup)))
        log(h,seen,len(lookup),len(more),now()-start)
    log('WALL',now()-start)
if __name__=='__main__':caps()
