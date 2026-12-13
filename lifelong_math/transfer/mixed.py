"""New random tape experiment, without gold information in assignment or ranking."""
from rank import *
R=64
def draw(sizes,case):
    rng=np.random.default_rng([93731,case])
    shared=[];admit=[]
    for n in sizes:
        treated=rng.random((1,R))<.5
        shared.append(treated[0])
        coin=rng.random((n,R))<.5
        admit.append(np.stack((np.where(treated,coin[0],coin),np.where(~treated,coin[0],coin))))
    return np.array(shared),np.concatenate(admit,axis=1) if admit else np.empty((2,0,R),bool)
def main():
    import resource
    st=time.perf_counter()
    verify(SOURCE,SOURCE_SHA)
    with SOURCE.open('rb') as src:
        for i,span in enumerate(spans('test')):
            j=span['case'];out=Path(f'runs/mixed/{j}.npz')
            if out.exists():continue
            shape=json.loads(Path(f'runs/shape/{j}.json').read_text())
            assign,masks=draw(shape['blocks'],j)
            n=sum(shape['blocks']);raw=read(src,span)
            s,_=schedule(raw)
            docs=[m for block in s for m in block]
            length,tf=features(docs,raw['question']);cost=np.array(shape['length'],dtype=int)
            pos=np.zeros((2,R,n),dtype=np.int16)
            cuts=np.zeros((2,R,2),dtype=np.int16)
            assert n<32767
            for mode in range(2):
                for k in range(R):
                    for side in range(2):
                        mask=masks[mode,:,k]
                        sel=np.flatnonzero(mask if side==0 else ~mask)
                        idx=sel[score(length[sel],tf[sel])]
                        pos[mode,k,idx]=(np.arange(len(idx))+1)*(1 if side==0 else -1)
                        cuts[mode,k,side]=np.cumsum(cost[idx]).searchsorted(256,side='right')
            assert np.all(pos!=0)
            out.parent.mkdir(exist_ok=True,parents=True)
            tmp=out.with_suffix('.tmp')
            with tmp.open('wb') as f:np.savez_compressed(f,pos=pos,cuts=cuts,assign=assign)
            tmp.replace(out)
            if i%100==0:print(i,round(time.perf_counter()-st,2),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    print('done',time.perf_counter()-st)
if __name__=='__main__':main()
