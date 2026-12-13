from harness import *
from trial import save,load,signal,resource
import sys
def run(st,key,seed,rate):
    tiny=st=='tiny'
    assert st in ('tiny','dev','rep')
    fn=Path('results')/('D-'+st)/f'{key}_{seed}_{rate}.gz'
    if fn.exists() and not tiny:return
    signal.alarm(7);start=now()
    fit=key in ('ptrNeg','ptrDual','ptrDualClass') or tiny
    if fit:
        a,stats=pointer.fit(key,seed,rate,4 if tiny else 80,96 if tiny else 768)
        if not tiny:t.save(dict(voc=a.voc,models={k:m.state_dict() for k,m in a.models.items()}),Path('models')/f'{st}_{key}_{seed}_{rate}.pt')
    else:a=loadnet(key,seed,rate);stats={}
    fitsec=now()-start
    rows=[]
    for case in ['id','syntax','implicit','nonce','mixed']:
        for i in (range(111,112) if tiny else range(4) if st=='dev' else range(40,46)):
            n,w,d=getworld(case,i)
            z=measure(key,extended(key,w,d),a,a);z.update(seed=n,case=case);rows.append(z)
    sec=now()-start
    save(fn,dict(key=key,stage=st,sec=sec,seed=seed,lr=rate,fit=fit,train=fitsec,rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,rows=rows,stats=stats))
    print(key,seed,rate,round(sec,2),*[round(mean(u['scores']['exact'] for u in rows if u['case']==c),3) for c in ['id','syntax','implicit','nonce','mixed']]);signal.alarm(0)
if __name__=='__main__':
    for key in sys.argv[2].split(','):run(sys.argv[1],key,int(sys.argv[3]),float(sys.argv[4]))
