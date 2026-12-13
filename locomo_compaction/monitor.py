"""Read-only aggregate progress. No scores or construction feedback."""
import json,time,collections
from pathlib import Path
p=Path('eval')
m=json.load(open('frozen_evaluation_manifest.json'))
cnt=collections.Counter();last=[];e=collections.Counter();calls=0
for f in p.glob('conv-*/*_*/*.json'):
    r=json.load(open(f));cnt[f.parent.name]+=1;last.append(r['ended'])
    calls+=sum(not x['shared'] for x in r['calls'])
    for d in r['calls']:
        if d.get('error'):e[str(d['error'])[:35]]+=1
print('elapsed min',round((time.time()-m['locked'])/60,1),'updates',sum(cnt.values()),'of 1010',dict(cnt),'submitted',calls,'last',round(time.time()-max(last or [time.time()]),1),'s ago','request issues',dict(e))
print('predictions',sum(sum(1 for r in open(f)) for f in Path('qa/eval').glob('conv-*/*.jsonl')),'of 7445',flush=True)
