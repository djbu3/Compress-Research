from study import *
import beat
from functools import lru_cache
from statistics import mean
from pathlib import Path
@lru_cache(None)
def get(k,stage,seed=810,lr=.035):
    f=ROOT/stage/name(k,seed,lr)
    out=bench.gz(str(f)+'.gz')
    d=bench.read(str(f)+'.json')
    if stage=='dev':
        text=(ROOT/'logs'/(f.name+'.time')).read_text()
        d.update({key:float(value) for key,value in re.findall(r'([a-z_]+)=([0-9.]+)',text)})
        assert d['exit']==0
    else:d.update(wall=0,peak_kib=0)
    return out,d
def scores(d,key='b80'):
    return np.array([[r[key] for r in d[v]['rows']] for v in ('plain','paraphrase')])
def ledger(stage):
    rows=[];meta=[]
    for plan in predictions():
        k=plan['method'];ref=plan['baseline']
        a,ma=get(k,stage);b,mb=get(ref,stage)
        delta=scores(a)-scores(b)
        conditions=delta.mean(axis=1)
        byhistory=delta.mean(axis=0)
        z=beat.effect(byhistory)
        assert scores(a,'bytes').tolist()==scores(b,'bytes').tolist()
        assert scores(a,'tokens').tolist()==scores(b,'tokens').tolist()
        x=dict(plan)
        x.update(seed=810,train_seeds=[10,11,12,13,50,51,52,53],dev_seeds=[s for s,h in bench.block(stage)],
              metric='b80',expected=float(plan['expected_pp'])/100,drop='mean below .02 or wording below -.01',
              baseline_score=float(scores(b).mean()),score=float(scores(a).mean()),delta=z['diff'],se=z['se'],z=z['z'],
              plain_delta=float(conditions[0]),paraphrase_delta=float(conditions[1]),runtime_s=ma['wall'],baseline_runtime_s=mb['wall'],
              train_s=ma['train_s'],params=ma['params'],baseline_params=mb['params'],peak_kib=ma['peak_kib'],
              search_ms=float(scores(a,'search').mean()),conclusion='lead on development only' if beat.gate(byhistory,conditions,'dev') else 'no lead',
              direction='higher is better',body='atomic',timing_unit='method, shared comparisons')
        rows.append(x)
        print(plan['id'],k,ref,round(100*z['diff'],2),x['conclusion'])
    for f in sorted((ROOT/stage).glob('*.json')):
        d=bench.read(f)
        result,t=get(d['key'],stage,d['seed'],d['lr'])
        r={k:d.get(k,'') for k in ['key','seed','lr','params','parameter_bytes','vocabulary_bytes','loss_before','loss_after','unused','train_s']}
        for k in ['b48','b80','b128','b256','k1','k3','k5','k10','k20','pres','full','one','multi','time','open','bytes','tokens','write','index','search']:
            r[k]=float(scores(result,k).mean())
        r.update(plain=float(scores(result)[0].mean()),paraphrase=float(scores(result)[1].mean()),wall=t['wall'],peak_kib=t['peak_kib'])
        meta.append(r)
    prefix='' if stage=='dev' else 'tiny_'
    p=ROOT/(prefix+'ledger.jsonl')
    if p.exists():assert [json.loads(v) for v in p.read_text().splitlines()]==rows
    else:p.write_text(''.join(json.dumps(x,allow_nan=False)+'\n' for x in rows))
    with (ROOT/(prefix+'models.csv')).open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(meta[0]));w.writeheader();w.writerows(meta)
if __name__=='__main__':ledger(sys.argv[1])
