from compare import *
import compare
def matched(x,qs,arm,cache,subset=None,short=False,blind=False):
    a=arm+'__'
    if 'ce' not in cache or a+'wide' not in cache['ce']:return
    c=cache['ce'];z=cache['mini'];n=len(x)
    bm=lexical(invindex(x),qs)
    g=groups(x,'pair');lp=lexical(invindex([visible(x,t,'pair') for t in g]),qs)
    docs=z[a+'one'];pd=z[a+'pair']
    den=z['Q']@docs.astype('f').T;hy=norm(den)+norm(bm);pden=z['Q']@pd.astype('f').T
    s=c[a+'one'];p=c[a+'pair']
    for name,y,idx,base,sz in [('single96',s,c[a+'wide'],hy,docs.nbytes),('pair96',p,c[a+'ptop'],pden,pd.nbytes),('lexpair32',p,c[a+'ltop'],lp,0)]:
        r=order(shortlist(y,idx,base))
        yield name,(r if name.startswith('single') else flatten(r,g,n)),sz,idx.shape[1],None
    peers=[set() for _ in x]
    for e,t in enumerate(g):
        if len(t)>1:
            for i in t:peers[i].add(e)
    for name,base,sz in [('lex',bm,0),('hy',hy,docs.nbytes)]:
        for width in [10,32]:
            inds=c[a+name][:,:width]
            calls=inds.shape[1]+np.mean([len(set().union(*(peers[i] for i in row))) for row in inds])
            for m in ['max','lift']:
                yield name+m+str(width),order(exchange(x,s,p,inds,base,m)),sz,calls,None
    # Session late-interaction hybrid. Keep date groups ranked, then chronological within each.
    d=dates(x);sp=[list(seq) for k,seq in itertools.groupby(range(n),key=lambda i:d[i])]
    mx=np.stack([den[:,t].max(axis=1) for t in sp],axis=1)
    lex=lexical(invindex(['\n'.join(x[i] for i in l) for l in sp]),qs)
    mix=norm(mx)+norm(lex)
    yield 'late',flatten(order(mix),sp,n),docs.nbytes,0,None
    # Additional adaptation explicitly ordering records within a session by the hybrid score.
    col=np.array([k for k,u in enumerate(sp) for _ in u])
    yield 'late_inner',order(-order(mix).argsort(axis=1)[:,col].astype('f')+.001*hy),docs.nbytes,0,None
def run_extra(job,cohort):
    compare.variants=matched
    # Merge immutable caches into a new job without rewriting the original.
    for h in ids(cohort):
        src=Path('emb',job,h);alias='ext_'+job;dst=Path('emb',alias,h)
        dst.mkdir(exist_ok=True,parents=True)
        for p in [Path('jobs',job,h+'.json'),src/'mini.npz',src/'mini.json',src/'ce.json']:
            dest=Path('jobs',alias,p.name) if p.parent.name==job else dst/p.name
            dest.parent.mkdir(parents=True,exist_ok=True)
            if not dest.exists():dest.hardlink_to(p)
            assert dest.read_bytes()==p.read_bytes()
        assert read(src/'ext.json')['digest']==read(src/'ce.json')['digest']
        c=dict(np.load(src/'ce.npz'));c.update(dict(np.load(src/'ext.npz')))
        npfile(dst/'ce.npz',**c)
    run(alias,cohort,'match','raw|B1_F|JG_F|event_all|atom_all',None)
if __name__=='__main__':run_extra(*sys.argv[1:])
