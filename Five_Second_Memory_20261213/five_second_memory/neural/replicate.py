"""Execute independently named replication batches with previously frozen weights."""
from neural.adapter import load,evaluate
from neural import study
import bench,beat
import csv,itertools,numpy as np,signal,json,sys
from pathlib import Path
from time import perf_counter
KEYS='nn linear hidden phrase deep hard joint marginal grammar schema'.split()
PAIRS=[('hidden','linear'),('hidden','nn'),('hidden','grammar'),('linear','joint'),('phrase','linear'),('deep','phrase'),('deep','hidden'),('hard','linear'),('marginal','linear'),('deep','nn'),('deep','grammar')]
def run(keys,stage):
    histories=bench.block('tiny') if stage=='smoke' else sum((bench.block('rep',p) for p in range(3)),[])
    for key in keys:
        t=perf_counter()
        model=load(key)
        results={v:evaluate(key,model,histories,v) for v in ['plain','paraphrase']}
        path=Path('neural',stage,key+'.gz')
        if path.exists():
            prior=bench.gz(path)
            assert all([row['items'] for row in results[v]['rows']]==[row['items'] for row in prior[v]['rows']] for v in results)
        else:bench.writegz(path,results)
        print(stage,key,len(histories),*[round(r['mean']['b80'],5) for r in results.values()],round(perf_counter()-t,3))
def check():
    # Leakage control on one smoke history only. Test that each frozen
    # prediction ignores gold paths, answer and class, and model repro fits.
    for key in KEYS:
        M=load(key)
        m=study.learn_model(key,810,.035,False)
        assert M['voc']==m['voc']
        assert all(np.array_equal(x,y) for x,y in zip(M['params'],m['params'],strict=True))
        assert all(np.isfinite(x).all() for x in M['params'])
        staged=bench.gz('neural/smoke/'+key+'.gz')
        for v in ['plain','paraphrase']:
            results=staged[v]
            for rec in results['rows']:
                s,h=rec['seed'],rec['family'];sess,q=bench.inputs(s,h,v)
                def changed(_,a,b,I,text):
                    if key in study.GATE:return study.controls.evaluate(key,a,b,I,text)
                    return study.execute(key,M,b,I,text)
                muted=[(t,bench.CATS[3-bench.CATS.index(c)],[[sess[0][0]]],'REMOVED') for t,c,ps,ans in q]
                trial=bench.run_one(s,h,'atomic',key,v,changed,(sess,muted),None if key in study.GATE else study.prepare)
                assert [a['top'] for a in rec['items']]==[a['top'] for a in trial['items']]
        print('refit and altered labels passed',key)
def summary(stage):
    data={k:bench.gz(Path('neural',stage,k+'.gz')) for k in KEYS}
    rows=[];methods=[]
    def means(k,metric):
        return np.array([[z[metric] for z in data[k][v]['rows']] for v in ['plain','paraphrase']])
    for k in KEYS:
        t=means(k,'b80')
        meta=load(k)
        methods.append(dict(key=k,n=t.shape[1],params=(sum(meta['modules']) if k!='nn' else 0),
                             plain=t[0].mean(),paraphrase=t[1].mean(),**{f:means(k,f).mean() for f in
                        ('b48','b80','b128','b256','pres','full','k1','k3','k5','k10','k20','one','multi','time','open','bytes','tokens','index','search','write')}))
    for k,ref in PAIRS:
        d=means(k,'b80')-means(ref,'b80')
        avg=d.mean(axis=0);condition=d.mean(axis=1)
        rows.append(dict(key=k,ref=ref,plain=condition[0],paraphrase=condition[1],
                         **beat.effect(avg),passes=beat.gate(avg,condition,'rep') if stage=='rep' else None))
    for n,rs in [('paired',rows),('summary',methods)]:
        with Path('neural',stage,n+'.csv').open('w') as f:
            w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
    print(stage,len(rows),len(methods))
if __name__=='__main__':
    signal.alarm(7)
    stage,key=sys.argv[1:]
    assert stage in ('smoke','rep')
    if key=='summary':summary(stage)
    elif stage=='smoke' and key=='check':check()
    else:
        keys=key.split(',')
        assert all(k in KEYS for k in keys)
        run(keys,stage)
