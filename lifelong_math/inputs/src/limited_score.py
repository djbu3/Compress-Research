from compare import *
import compare
orig=compare.variants
def limited(x,qs,arm,c,subset=None,short=False,blind=False):
    yield from orig(x,qs,arm,c,None,True)
    z=c['mini'];a=arm+'__';key=a+'one';v=z[key];bm=lexical(invindex(x),qs)
    l=c['e5']
    scores=l['one_'+key]
    for m,y,b in [('hy',norm(bm)+norm(z['Q']@v.astype('f').T),v.nbytes),('lex',bm,0)]:
        idx=l[m+'_'+a+m]
        yield 'ce_'+m+'32',order(shortlist(scores,idx,y)),b,idx.shape[1],None
def score():
    # Keep extra scores in a separate namespace while using the core scorer unchanged.
    for h in TEST:
        p=Path('emb/limit',h);c=dict(np.load(p/'limit.npz'))
        assert read(p/'limit.json')['digest']==read(p/'e5.json')['digest']
        d=dict(np.load(p/'e5.npz'))
        d.update({k.split('__')[-1]+'_'+k:v for k,v in c.items()})
        npfile(p/'e5.npz',**d)
    compare.variants=limited
    run('limit','test','limit','.*',None)
if __name__=='__main__':score()
