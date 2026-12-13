from bench import *
def controls(a):
    return [('atomic',k) for k in rank.BASE+['schema']] if a=='classical' else [(kind,k) for kind in ('event','raw','latest') for k in ('bm25','schema','ppr')]
def main():
    _,size,which,var=sys.argv
    out=[];t0=now()
    for kind,k in controls(which):
        r=run(block(size),kind,k,var)
        show(r);path=f'scores/baselines/{size}_{kind}_{k}_{var}.gz'
        writegz(path,r);out.append(dict(method=k,kind=kind,**r['mean']))
    dump(f'scores/baselines/{size}_{which}_{var}.json',out)
    if which=='classical' and size=='gate' and var=='plain':
        d={z['method']:z for z in out}
        assert d['bm25']['o_multi']>=.6 and d['bm25']['o_multi']-d['bm25']['multi']>=.1 and d['bm25']['b80']-d['random']['b80']>=.05
    print('time',now()-t0)
if __name__=='__main__':main()
