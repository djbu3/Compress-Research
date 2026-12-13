from harness import *
import sys,resource,signal,freeze
from trial import save,load
from cases import getworld
from transfer import fewrel,metrics,cue
MAIN='oracle hand near linear cnn transformer ptrClass ptrCopy ptrRandom ptrKeyRule ptrClosedMask ptrMask'.split()
PAIRED=['ptrClosedMask','ptrMask']
FITS=[(17,.012),(17,.006),(53,.012),(53,.006)]
def equal(a,b):
    assert a.voc==b.voc
    for k in a.models:
        assert all(t.equal(x,y) for x,y in zip(a.models[k].parameters(),b.models[k].parameters(),strict=True))
def checkbatch(a,w):
    if a is None:return
    for func,seq in [(a.ask,[u[0] for u in w[2]]),(a.write,list(w[0][0][1]))]:
        assert func(seq)==func(seq[::-1])[::-1]
        assert func(seq)[0]==func(seq[:1])[0]
def natural(key,a,smoke):
    rows=fewrel.load(smoke=smoke);texts=[r['text'] for r in rows]
    labels=[]
    for x in texts:
        first,second=policy.mentions(x)
        labels.append((first,second) if cue.cue(x) else (second,first))
    start=now()
    if key=='cue':p=[(u,2,v,0) for u,v in labels]
    elif key=='first':p=[(*[policy.mentions(x)[0],2,policy.mentions(x)[1]],0) for x in texts]
    else:p=[w for chunk in range(0,len(texts),64) for w in a.write(texts[chunk:chunk+64])]
    latency=1000*(now()-start)/len(rows)
    vals=[(u,v) for u,_,v,_ in p]
    report=metrics.summary(rows,vals,labels,draws=100 if smoke else 10000)
    report['invalid']=mean(u==v or '?' in (u,v) for u,v in vals)
    report['typed']=mean((u,r,v)==(d['child'],2,d['parent']) for (u,r,v,s),d in zip(p,rows)) if key not in ('cue','first') else None
    report['ms']=latency
    return dict(summary=report,rows=[dict(key=d['key'],variant=d['variant'],pid=d['pid'],child_first=d['child_first'],pred=y,correct=int(x==(d['child'],d['parent']))) for d,x,y in zip(rows,vals,p)])
def main(mode,smoke):
    assert mode in ['few','test','axes']
    dest=Path('results')/(('demo-' if smoke else 'final-')+mode)
    if mode!='axes' and not smoke:freeze.verify()
    if not smoke and (dest/'DONE').exists():raise SystemExit('already sealed')
    for seed,lr in (FITS[:1] if smoke or mode=='axes' else FITS):
        primary=(seed,lr)==FITS[0]
        keys=MAIN if primary else PAIRED
        if mode=='few':keys=['first','cue','near','hand','cnn','linear','transformer','ptrMask'] if primary else ['ptrMask']
        if mode=='axes':keys=['cnn','near','ptrMask','ptrClosedMask']
        for key in keys:
            t0=now()
            a=None if key in ('first','cue') else loadnet(key,seed,lr)
            if key=='ptrMask':equal(a,loadnet('ptrClosedMask',seed,lr))
            if smoke:checkbatch(a,synth.world(*synth.split('id',112)))
            if mode=='few':groups=['few']
            elif mode=='axes':groups=['id','bare','implicit','drift','nochange','neg','one','three','swap','nested','plain','lex','unique','clean']
            elif smoke:groups=['demo']
            else:groups=['test','newlex','newsyntax','renamed','aliases','filler'] if primary else ['test','newlex','renamed','filler']
            for case in groups:
                f=dest/f'{key}_{seed}_{lr}_{case}.gz'
                if f.exists() and not smoke:assert load(f)['key']==key;continue
                signal.alarm(7);start=now();rows=[];probes=[];extra={}
                if mode=='few':extra=natural(key,a,smoke)
                else:
                    for i in (range(112,113) if smoke else range(4 if mode=='axes' else 8)):
                        base='nonce' if case=='demo' else case
                        n,w,d=getworld(base,i);wv=extended(key,w,d);r=measure(key,wv,a,a)
                        r.update(seed=n,case=base)
                        for item in r['items']:
                            g=item['expected'];got=item['got']
                            item['untyped']=int(len(g)==len(got) and all((x[0],*x[2:])==(y[0],*y[2:]) for x,y in zip(g,got)))
                        r['scores']['untyped']=mean(q['untyped'] for q in r['items'])
                        rows.append(r)
                        if case in ('test','demo') and primary:probes.append(diagnose(a,key,i,'test' if case=='test' else 'id'))
                save(f,dict(key=key,seed=seed,lr=lr,case=case,sec=now()-start,rows=rows,probes=probes,natural=extra,rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
                signal.alarm(0)
            print(key,seed,lr,'elapsed',round(now()-t0,3))
    if not smoke:(dest/'DONE').write_text('complete\n')
if __name__=='__main__':main(sys.argv[1],sys.argv[2]=='smoke')
