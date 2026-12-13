from trial import *
import learn,csv
def registry(k):return list(csv.DictReader(open(f'plans/{k}.tsv'),delimiter='\t'))
def screen(key,stage,seed,lr):
    tiny=stage=='tiny';assert stage in ('tiny','dev','rep')
    file=Path('results')/('search-'+stage)/f'{key}_{seed}_{lr}.gz'
    if file.exists() and not tiny:return
    signal.alarm(7)
    n,steps=(96,4) if tiny else (768,80)
    t0=now()
    if key.startswith('ptr'):
        import pointer
        a,stats=pointer.fit(key,seed,lr,steps,n)
    else:a,stats=learn.bound('cnn' if key=='cnnB' else key,seed,lr,steps,n)
    train_s=now()-t0
    cases={'id':1,'syntax':1} if tiny else ({'id':4,'syntax':4,'implicit':4} if stage=='dev' else {'id':6,'syntax':6,'implicit':6})
    if key.startswith('ptr') or key=='cnnB':
        import cases as scen
        cases.update(nonce=1 if tiny else cases['id'])
        rows=scen.evaluate(a,key,cases,120 if tiny else 0 if stage=='dev' else 40)
    else:rows=evaluate(a,cases,120 if tiny else 0 if stage=='dev' else 40)
    if not tiny:
        t.save(dict(voc=a.voc,models={k:m.state_dict() for k,m in a.models.items()}),Path('models')/f'{stage}_{key}_{seed}_{lr}.pt')
    dur=now()-t0
    save(file,dict(key=key,stage=stage,seed=seed,lr=lr,steps=steps,n=n,stats=stats,train=train_s,sec=dur,rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,rows=rows))
    print(key,seed,round(dur,3),pretty(rows));signal.alarm(0)
if __name__=='__main__':
    stage,sweep,seed,lr=sys.argv[1:]
    keys=list(dict.fromkeys(z for row in registry(sweep) for z in (row['reference'],row['policy']))) if len(sweep)==1 else sweep.split(',')
    for key in keys:screen(key,stage,int(seed),float(lr))
