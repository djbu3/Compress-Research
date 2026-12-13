from neural import *
from tokenizers import Tokenizer
def chunkjob(job):
    start=now()
    t=Tokenizer.from_file('/model/tokenizer.json');enc=load('mini');ce=load('ce')
    for path in sorted(Path('jobs',job).glob('*.json')):
        d,p,digest=prep(path);qs=d['qs'];report=p/'chunks.json'
        if report.exists() and read(report)['digest']==digest:continue
        x=d['arms']['raw']['records'];s=''.join(r+'\n' for r in x)
        z=t.encode(s,add_special_tokens=False);u=z.offsets
        ends=np.cumsum([len(r)+1 for r in x])
        chunks=[];ix=[]
        for i in range(0,len(u),224):
            a=u[i][0];b=u[min(i+255,len(u)-1)][1]
            chunks.append(s[a:b])
            ix.append([j for j,(lo,hi) in enumerate(zip([0]+ends.tolist()[:-1],ends)) if min(hi-1,b)>max(lo,a)])
            if i+256>=len(u):break
        assert set(sum(ix,[]))==set(range(len(x)))
        q=np.load(p/'mini.npz')['Q']
        v,c=forward(enc,chunks);v=v.astype('f2')
        dense=q@v.astype('f').T
        pool=order(dense)[:,:128]
        r,charge=forward(ce,[(qs[j],chunks[i]) for j,row in enumerate(pool) for i in row],True)
        rank=np.take_along_axis(pool,order(r.reshape(pool.shape)),axis=1)
        npfile(p/'chunks.npz',doc=v,anchor=pool,rerank=rank)
        emit(report,dict(digest=digest,ix=ix,stats=dict(chunk=c,ce=charge)))
        log(d['h'],len(ix),now()-start)
    log('WALL',now()-start)
if __name__=='__main__':chunkjob(sys.argv[1])
