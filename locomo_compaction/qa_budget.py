import csv,json,collections
from pathlib import Path
from summarize import write
rows=[]
for p in sorted(Path('qa/eval').glob('conv-*/*.jsonl')):
    scores=[json.loads(l) for l in p.read_text().splitlines()]
    for cat,subset in [('qa14',[r for r in scores if r['category']<5]),('cat5',[r for r in scores if r['category']==5])]:
        n=len(subset);total=sum(r['score'] for r in subset)
        rows.append(dict(conv=p.parent.name,arm=p.stem,cat=cat,n=n,errors=sum(bool(r['error']) for r in subset),length_errors=sum(r['error']=='length' for r in subset),long=sum(r['out_tokens']>64 for r in subset),mean=total/n,censored_mean=sum(r['score'] for r in subset if r['out_tokens']<=64)/n))
write('qa/eval/censored.csv',rows)
