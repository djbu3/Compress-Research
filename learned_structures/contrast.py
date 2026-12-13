import sys
from harness import *
from trial import save,signal
def start(stage):
    assert stage in ('tiny','dev')
    for k in ['near','nearClass','ptrMask','ptrClosedMask','ptrKeyRule','cnn','hand']:
        signal.alarm(7)
        tic=now();a=loadnet(k);rows=[]
        for case in ['id','nonce','syntax','implicit','mixed']:
            for i in (range(110,111) if stage=='tiny' else range(4)):
                seed,w,keys=getworld(case,i);r=measure(k,extended(k,w,keys),a,a);r.update(case=case,seed=seed)
                rows.append(r)
        probes=[diagnose(a,k,i) for i in (range(110,111) if stage=='tiny' else range(4))]
        save('results/contrast-'+stage+'/'+k+'.gz',dict(key=k,sec=now()-tic,rows=rows,probes=probes))
        print(k,*[round(mean(r['scores']['exact'] for r in rows if r['case']==c),3) for c in ['id','nonce','syntax','implicit','mixed']],round(now()-tic,3))
        signal.alarm(0)
if __name__=='__main__':start(sys.argv[1])
