"""Fixed pool V0-V3 replay. The reference is withheld from constructor decisions."""
from chain import *
from construct import audit_batches,triple,admitted
from signatures import check
from optimize import solve
import csv,random
def evaluate(src):
    log=json.loads(src.read_text())
    if 'pool' not in log:return
    facts,pool=log['facts'],log['pool']
    dest=Path('verifier')/log['conv']/src.name
    if dest.exists():return
    keys=[i for i,c in pool.items() if c['stage']]
    rng=random.Random(17);rng.shuffle(keys)
    out={'src':str(src),'calls':[],'errors':[]}
    def call(prompt,limit,kind):
        d=infer(prompt,limit,kind);out['calls'].append(dict(d,prompt=prompt));return d
    batch=[{i:triple(facts,pool[i]) for i in keys[k:k+8]} for k in range(0,len(keys),8)]
    labels=audit_batches(batch,call,out,'V0')
    out['reference']=labels
    if log['conv']=='conv-41' and log['session']==1:
        # All possible target edges for each new merge, using its local sources plus all target sources.
        full={i:triple(facts,dict(c,claimed=list(facts))) for i,c in pool.items() if i.startswith('c')}
        out['dense']=audit_batches([full],call,out,'dense')
    out['reference_seconds']=sum(r['seconds'] for r in out['calls'] if r['kind']=='V0')
    out['V3']=log['final']
    out['V0']=solve(facts,pool,admitted(pool,labels),1000)
    t=time.perf_counter()
    sig={i:check([facts[k]['text'] for k in pool[i]['claimed']],pool[i]['text']) for i in keys}
    out['signature_seconds']=time.perf_counter()-t
    for method,key in [('V1','flat'),('V2','structured')]:
        ed={i:c['claimed'] for i,c in pool.items() if not c['stage'] or sig[i][key]}
        out[method]=solve(facts,pool,ed,1000)
    dump(dest,out)
def report():
    rows=[];costs=[]
    for p in sorted(Path('verifier').glob('conv-*/*.json')):
        out=json.loads(p.read_text());log=json.loads(Path(out['src']).read_text())
        for v in ['V0','V1','V2','V3']:
            solved=out[v]
            for i,x in out['reference'].items():
                ids=log['pool'][i]['claimed']
                valid=(all(set(s)=={'Y'} for s in x) if x and 'U' not in ''.join(x) else None)
                retained=solved['edges'].get(i,[])
                row=dict(conv=log['conv'],session=log['session'],policy=v,id=i,valid=valid,admitted_all=set(retained)==set(ids),admitted_any=bool(retained),selected=i in solved['selected'],audited=(v=='V0' or (v=='V3' and i in log['judgments'])),tp=0,fp=0,tn=0,fn=0)
                if x and valid is not None:
                    for k,s,r in zip(ids,x[1],x[2]):
                        truth=x[0]+s+r=='YYY'
                        row[('t' if (k in retained)==truth else 'f')+('p' if k in retained else 'n')]+=1
                rows.append(row)
            calls=[r for r in (log if v=='V3' else out)['calls'] if r['kind']==('audit' if v=='V3' else v)]
            costs.append(dict(conv=log['conv'],session=log['session'],policy=v,calls=len(calls),input=sum(r['in_tokens'] for r in calls),output=sum(r['out_tokens'] for r in calls),request_s=sum(r['seconds'] for r in calls),tokens=solved['tokens'],missed=len(solved['omitted'])))
    for file,data in [('verification_errors.csv',rows),('verification_cost.csv',costs)]:
        with open(file,'w') as f:
            w=csv.DictWriter(f,data[0].keys());w.writeheader();w.writerows(data)
    for v in ['V0','V1','V2','V3']:
        a=[r for r in rows if r['policy']==v and r['valid']!=None];cs=[r for r in costs if r['policy']==v]
        print(v, 'judged',len(a),'invalid',sum(not r['valid'] for r in a),'bad accepted all',sum(not r['valid'] and r['admitted_all'] for r in a),'valid rejected',sum(r['valid'] and not r['admitted_all'] for r in a),'TP FP TN FN',[sum(r[k] for r in a) for k in ['tp','fp','tn','fn']],'calls input output',[sum(r[k] for r in cs) for k in ['calls','input','output']])
if __name__=='__main__':
    t=time.time()
    paths=[Path(sys.argv[1])/c/'JS_B'/f'{k:03}.json' for c in sys.argv[2].split(',') for k in range(1,4)]
    with ThreadPoolExecutor(12) as ex:list(ex.map(evaluate,paths))
    print('wall',time.time()-t)
    report()
