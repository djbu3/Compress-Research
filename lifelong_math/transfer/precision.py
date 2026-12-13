"""Additional matched-variance check. Sampling and ranking read no labels."""
from rank import *
from time import perf_counter
import gzip
R=64
def draws(n,sizes,case):
    # A random input stream of R independent tapes, indexed only by Monte Carlo replica and clock.
    # Every arriving group consumes one fresh mark per record. Its first mark is also the group coin.
    u=np.random.default_rng([980213,case]).random((n,R))<.5
    v=np.repeat(u[np.cumsum([0]+sizes[:-1])],sizes,axis=0) if n else u
    return u,v
def run():
    import resource
    verify(SOURCE,SOURCE_SHA)
    start=perf_counter()
    with SOURCE.open('rb') as src:
        for i,span in enumerate(spans('test')):
            case=span['case'];out=Path(f'runs/antithetic/{case}.npz')
            if out.exists():continue
            shape=json.loads(Path(f'runs/shape/{case}.json').read_text());row=read(src,span)
            sessions,_=schedule(row);alltext=[m for s in sessions for m in s]
            sizes=shape['blocks'];n=sum(sizes)
            u,v=draws(n,sizes,case)
            length,tf=features(alltext,row['question']);cost=np.array(shape['length'],dtype=int)
            assert n<65535
            # Each arm stores rank of all retained items and cuts, so all delivery decisions precede scoring.
            positions=np.zeros((2,R,2,n),dtype=np.uint16)
            stops=np.zeros((2,R,2,1+len(K)+len(B)),dtype=np.uint16)
            for j,t in enumerate((u,v)):
                for r in range(R):
                    for s in range(2):
                        sel=np.flatnonzero(t[:,r] if s==0 else ~t[:,r])
                        rank=sel[score(length[sel],tf[sel])]
                        positions[j,r,s,rank]=np.arange(len(rank))+1
                        stops[j,r,s,:]=[len(rank),*[min(k,len(rank)) for k in K],*np.cumsum(cost[rank]).searchsorted(B,side='right')]
            assert np.all((positions[:,:,0,:]>0)!=(positions[:,:,1,:]>0))
            out.parent.mkdir(exist_ok=True,parents=True)
            tmp=out.with_suffix('.tmp')
            with tmp.open('wb') as f:np.savez_compressed(f,pos=positions,stops=stops)
            tmp.replace(out)
            if i%50==0:print(i,round(perf_counter()-start,2),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    print('done',round(perf_counter()-start,2))
if __name__=='__main__':run()
