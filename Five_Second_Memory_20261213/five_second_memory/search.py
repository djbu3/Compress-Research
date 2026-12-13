"""Run complete contrasts with independent timers and append-only result ledger."""
from bench import *
import controls,free,beat,signal,csv,importlib
def engine(key,q,v,I,text):
    if key in controls.BASE+['schema','grammar','content','cosine','date'] or key.startswith(('prf_','neighbor_','mmr_','ppr_','bm_')):
        return controls.evaluate(key,q,v,I,text)
    if key in lexical:return free.lexical(key,q,v,I,text)
    m=importlib.import_module(key.split(':')[0])
    return m.rankdoc(key.split(':')[1],q,v,I,text)
def plan(n):
    return list(csv.reader(open('plans/'+n+'.tsv'),delimiter='\t'))
lexical={a[0] for a in plan('lex')}
def stamp():
    import subprocess
    return subprocess.check_output(['git','rev-parse','--short','HEAD'],text=True).strip()
def timeout(*_):raise TimeoutError('seven second guard reached')
def job(key,stage,part=0,final=False):
    dest=Path(f'scores/{stage}/{part}/{key.replace(":","-")}.gz')
    if dest.exists():
        v=gz(dest)
        assert v['key']==key and v['stage']==stage and v['part']==part
        return v
    signal.signal(signal.SIGALRM,timeout);signal.setitimer(signal.ITIMER_REAL,6.9)
    t=now()
    try:
        rows={};variants=['plain'] if stage=='final' else ['plain','paraphrase']
        prep=None
        if ':' in key:
            m=importlib.import_module(key.split(':')[0])
            if hasattr(m,'prepare'):prep=lambda I:m.prepare(key.split(':')[1],I)
        for var in variants:
            r=run(block(stage,part,final),'atomic',key,var,engine=engine,prepare=prep)
            assert r['mean']['pres']==1 and not r['mean']['invented']
            rows[var]=r
        item=dict(key=key,stage=stage,part=part,views=rows,seconds=now()-t,peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
        writegz(dest,item)
        with open('logs/jobs.jsonl','a') as f:print(json.dumps(dict(key=key,stage=stage,part=part,wall=now()-t,peak=item['peak_KiB'])),file=f)
        return item
    finally:signal.setitimer(signal.ITIMER_REAL,0)
def compare(a,b,k):
    def matrix(o):return np.array([[x[k] for x in u['rows']] for u in o['views'].values()])
    x=matrix(a);y=matrix(b);d=x-y
    return dict(score=float(x.mean()),base=float(y.mean()),**beat.effect(d.mean(0)),conditions=d.mean(1).tolist())
def runner(name,stage):
    rev=stamp();ledger=Path('logs/'+stage+'.jsonl')
    used={json.loads(x)['id'] for x in ledger.read_text().splitlines()} if ledger.exists() else set()
    for i,(key,ref,direction,hyp,nxt) in enumerate(plan(name)):
        label=name+'-'+str(i+1).zfill(2)
        if label in used:continue
        b=job(ref,stage);a=job(key,stage)
        k=direction.rstrip('-');sign=-1 if direction.endswith('-') else 1
        results={m:compare(a,b,m) for m in ['b80','b48','b128','b256','multi','one','open','time','k3','k5','search','frac','tokens','bytes']}
        x=results[k];e=results['b80']
        delta=[np.mean([va['rows'][j]['b80']-vb['rows'][j]['b80'] for va,vb in zip(a['views'].values(),b['views'].values())]) for j in range(len(block(stage)))]
        lead=beat.gate(delta,e['conditions'],stage)
        ok=sign*x['diff']>=.02-1e-8
        verdict='Supports prediction' if ok else 'Reversed' if sign*x['diff']<=-.02+1e-8 else 'Below threshold'
        z=dict(id=label,revision=rev,stage=stage,method=key,baseline=ref,hypothesis=hyp,prediction=direction,seed=block(stage),runtime_s=a['seconds'],reference_s=b['seconds'],score=x['score'],base=x['base'],diff=x['diff'],z=x['z'],peak_KiB=a['peak_KiB'],conclusion=verdict,advance=lead,next=nxt,metrics=results)
        with open(ledger,'a') as f:print(json.dumps(z,allow_nan=False),file=f)
        print(label,key,k,round(x['diff']*100,2),round(e['score']*100,2),verdict,lead,round(a['seconds'],3))
if __name__=='__main__':runner(*sys.argv[1:])
