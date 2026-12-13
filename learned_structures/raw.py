from scorer import *
import numpy as np,sys,gzip,random,hashlib,resource
from textbase import api
def evaluate(engine,w):
    obs,y,qs=w
    tic=now();state=''
    for t,rows in obs:
        state+=''.join(synth.DATES[t]+' '+x+'\n' for x in rows)
        blob=policy.payload(state)
    write=1000*(now()-tic)
    docs=zlib.decompress(blob).decode().splitlines(True)
    assert docs==raw(w)[0]
    ix=np.random.default_rng(7894).permutation(len(qs))
    ranks=engine.run(docs,[qs[i][0] for i in ix])
    ranks={k:u[np.argsort(ix)] for k,u in ranks.items()}
    for key in ['random','name','length']:
        order=[]
        for text,*_ in qs:
            if key=='random':
                v=np.random.default_rng(int(hashlib.sha256(text.encode()).hexdigest()[:7],16)).random(len(docs))
            elif key=='name':v=[-int('@'+policy.mentions(text)[0] in d) for d in docs]
            else:v=list(map(len,docs))
            order.append(np.argsort(v,kind='stable'))
        ranks[key]=order
    ans={}
    for key,v in ranks.items():
        z=flat(key,w,v)
        z['scores'].update(write_ms=write)
        if key in engine.cost:
            d=engine.cost[key]
            z['scores'].update(load_ms=d['index_ms'],search_ms=d['search_ms']/len(qs))
        ans[key]=z
    return ans
def main(stage):
    prefix=Path('results')/('raw_'+stage);prefix.mkdir(exist_ok=True)
    assert stage in ['tiny','dev','final']
    if stage=='final':
        import freeze
        freeze.verify()
    t=now();e=api.load();print('load',now()-t,e.nparams)
    for cond in (['id','syntax'] if stage!='final' else ['test','newlex','newsyntax']):
        for i in range(1 if stage=='tiny' else 4 if stage=='dev' else 8):
            filename=prefix/f'{cond}_{i}.gz'
            if filename.exists() and stage!='tiny':continue
            start=now()
            import signal
            if stage=='tiny':signal.alarm(7)
            seed,c=synth.split(cond,130+i if stage=='tiny' else i)
            w=synth.world(seed,c)
            out=evaluate(e,w)
            duration=now()-start
            signal.alarm(0)
            record=dict(seed=seed,case=cond,rows=out,warm=duration,rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
            dest=filename.with_suffix('.tmp')
            dest.write_bytes(gzip.compress(json.dumps(record,separators=(',',':')).encode(),mtime=0));dest.replace(filename)
            print(filename,round(duration,2),{k:round(v['scores']['exact'],3) for k,v in out.items()})
if __name__=='__main__':main(sys.argv[1])
