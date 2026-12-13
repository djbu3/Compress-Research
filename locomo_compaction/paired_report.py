from summarize import *
from collections import Counter
rows=[]
for path in sorted(Path('paired').glob('*/JG_B/*.json')):
    base=load(load(path)['parent'])
    for arm in ['JS','JG','S2','D2','C2']:
        log=base if arm=='JS' else load(path.parent.parent/(arm+'_B')/path.name)
        d=log['final'];f=log['facts'];s=d['selected']
        rows.append(dict(conv=base['conv'],session=base['session'],arm=arm,targets=len(f),missed=len(d['omitted']),tokens=log['tokens'],
             identical_matrix_greedy=log.get('identical_closed_pool',{}).get('tokens'),same_input_hash=base['previous_hash'],
             added=sum(c['stage']==2 for c in log['pool'].values()),selected_s2=sum(i[0]=='t' for i in s),audited=len(log['audit_ids']),
             add_tokens=sum(r['in_tokens']+r['out_tokens'] for r in log['calls'] if r['kind']=='additional'),
             audit_tokens=sum(r['in_tokens']+r['out_tokens'] for r in log['calls'] if r['kind']=='audit'),errors=log['errors']))
write('paired/paired.csv',rows)
for a in ['JS','JG','S2','D2','C2']:
    rs=[r for r in rows if r['arm']==a]
    print(a,len(rs),{k:sum(r[k] or 0 for r in rs) for k in ('targets','missed','tokens','identical_matrix_greedy','added','selected_s2','audited','add_tokens','audit_tokens')})
