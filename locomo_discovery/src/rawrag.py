from compare import *
import compare
def go(job,cohort):
    for h in ids(cohort):
        p=Path('emb',job,h)
        z=read(p/'chunks.json');c=np.load(p/'chunks.npz')
        assert z['digest']==sha(Path('jobs',job,h+'.json').read_bytes())
        def chunks(x,qs,arm,cache,subset=None,short=False,blind=False):
            for rank in ['anchor','rerank']:
                a=c[rank];allseq=[];limits=[]
                for row in a:
                    idx=list(dict.fromkeys(j for k in row[:15] for j in z['ix'][k]))
                    limits.append(len(idx));allseq.append(idx+sorted(set(range(len(x)))-set(idx)))
                yield 'rawrag_'+rank,np.array(allseq),c['doc'].nbytes,0 if rank=='anchor' else a.shape[1],limits
        compare.variants=chunks
        run(job,h,'rag','raw',None)
    folder=Path('tables','rag_'+job)
    rs=sum((readcsv(folder/(h+'.csv')) for h in ids(cohort)),[])
    table(folder/'scores.csv',rs)
    avg=[]
    for (a,r,k,b),g in group(rs,'arm rank kind cut').items():
        ns=sum(int(i['n']) for i in g);ok=sum(int(i['ok']) for i in g)
        avg.append(dict(arm=a,rank=r,kind=k,cut=b,histories=len(g),n=ns,complete=ok,micro=100*ok/ns,**{key:np.mean([float(i[key]) for i in g]) for key in 'rate fraction spent returned tokens body key deployed ce nrows'.split()},**{key:sum(int(i[key]) for i in g) for key in 'missing conflict lost partial'.split()}))
    table(folder/'summary.csv',avg)
if __name__=='__main__':go(*sys.argv[1:])
