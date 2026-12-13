"""Post-hoc diagnostic on immutable final JG edges. Does the cap alone explain losses?"""
from pathlib import Path
import json
from collections import Counter
from optimize import solve
from summarize import write
def inspect():
    stats=[]
    with open('eval/closed_pool_solver.jsonl','w') as f:
        for p in sorted(Path('eval').glob('conv-*/JG_*/*.json')):
            r=json.loads(p.read_text())
            if 'final' not in r:continue
            edges=r['final']['edges']
            covered={j for targets in edges.values() for j in targets}
            lost=set(r['facts'])-covered
            cap=1000 if r['track']=='B' else sum(c['cost'] for c in r['pool'].values())+100
            s=solve(r['facts'],r['pool'],edges,cap)
            a=s['attempts'][-1]
            assert a.get('code')==0 or a['status']=='empty_pool',(p,a)
            assert not a.get('gap') or a['gap']<1e-7
            original=r.get('continuation',r['final'])
            omitted=set(original['omitted'])
            assert lost<=omitted
            stats.append(dict(trace=str(p),track=r['track'],rows=len(r['facts']),no_edge=len(lost),
                no_edge_current=sum(k.startswith('n') for k in lost),budget_omissions=len(omitted-lost),
                budget_current=sum(k.startswith('n') for k in omitted-lost),greedy_missed=len(omitted),
                exact_missed=len(s['omitted']),greedy_tokens=original['tokens'],exact_tokens=s['tokens'],
                identical=set(s['selected'])==set(original['selected']),status=a['status'],gap=a.get('gap'),seconds=s['seconds']))
            f.write(json.dumps(dict(trace=str(p),exact=s))+'\n')
    write('eval/closed_pool.csv',stats)
    for track in ['B','F']:
        part=[r for r in stats if r['track']==track]
        print(track,len(part),Counter(r['status'] for r in part))
        for key in ('rows','no_edge','no_edge_current','budget_omissions','budget_current','greedy_missed','exact_missed','greedy_tokens','exact_tokens','identical','seconds'):
            print(key,sum(r[key] for r in part),sum(bool(r[key]) for r in part))
        print('different row counts',sum(r['greedy_missed']!=r['exact_missed'] for r in part),'different cost',sum(r['greedy_tokens']!=r['exact_tokens'] for r in part))
if __name__=='__main__':inspect()
