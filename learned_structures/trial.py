from scorer import *
import torch as t,sys,signal,gzip,resource,os
import train
def save(path,value):
    f=Path(path);f.parent.mkdir(exist_ok=True,parents=True);tmp=f.with_suffix('.tmp')
    tmp.write_bytes(gzip.compress(json.dumps(value,separators=(',',':'),allow_nan=False).encode(),mtime=0));tmp.replace(f)
def load(path):return json.loads(gzip.decompress(Path(path).read_bytes()))
def pretty(rows):
    ks=['extract','bind','recall','program','full','exact','pair','mirror']
    return ' '.join(k+'='+str(round(mean(r['scores'][k] for r in rows),3)) for k in ks)
def evaluate(agent,cases,offset=0):
    rows=[]
    for case,n in cases.items():
        for i in range(offset,offset+n):
            seed,c=synth.split(case,i)
            w=synth.world(seed,c)
            z=measure(type(agent).__name__,w,agent,agent)
            z.update(seed=seed,case=case)
            rows.append(z)
    return rows
def run(arch,stage,seed,lr):
    tiny=stage=='tiny';assert stage in ('tiny','dev')
    key=f'{arch}_{seed}_{lr}'
    file=Path('results')/stage/(key+'.gz')
    if file.exists() and not tiny:return
    signal.alarm(7)
    start=now()
    n,steps=(96,4) if tiny else (768,80)
    if arch in ['oracle','hand']:
        a=None if arch=='oracle' else policy.Rules();stats={}
    else:a,stats=train.baseline(arch,seed,lr,steps,n)
    train_s=now()-start
    rows=evaluate(a,{'id':1,'syntax':1} if tiny else {'id':4,'syntax':4,'implicit':4},120 if tiny else 0)
    if stats and not tiny:
        t.save(dict(voc=a.voc,models={k:m.state_dict() for k,m in a.models.items()}),Path('models')/(key+'.pt'))
    dur=now()-start
    save(file,dict(key=key,stage=stage,arch=arch,seed=seed,lr=lr,steps=steps,n=n,stats=stats,train=train_s,sec=dur,rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,rows=rows))
    print(key,round(dur,3),pretty(rows));signal.alarm(0)
if __name__=='__main__':
    for arch in sys.argv[2].split(','):
        for lr in map(float,sys.argv[3].split(',')):run(arch,sys.argv[1],17,lr)
