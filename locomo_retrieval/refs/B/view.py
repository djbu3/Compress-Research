from pathlib import Path
import sys,json,re
from collections import Counter
base=Path.home()/'locomo_compaction'
c=sys.argv[1]; args=sys.argv[2:]
qs=json.loads((base/f'offline/conv-{c}.json').read_text())
ss=json.loads((base/f'inputs/conv-{c}.json').read_text())
idx={t['dia_id'][1:]:t for s in ss for t in s['turns']}
if args[0]=='check':
 rows=Path(f'conv-{c}.txt').read_text().strip().splitlines()
 for i,line in enumerate(rows):
    j,r=line.split(' ',1);assert int(j)==i,(i,line)
    assert (qs[i]['category']==5)==r.startswith('N '),(i,line)
    if r.startswith(('N ','X ')):continue
    for atom in re.split(r' \|\|? ',r):
        ids,text=atom.split(' ',1)
        for key in ids.split(','):assert key in idx,(i,line,key)
        assert text.strip()==text and text,(i,line)
 print(c,len(rows),len(qs),Counter('N' if ' N ' in r else 'X' if ' X ' in r else 'ok' for r in rows))
elif args[0]=='find':
 for key,t in idx.items():
    if re.search(args[1],t['text'],re.I):print(key,t['speaker'],t['text'])
else:
 for arg in args:
    k=arg[0];a,b=map(int,arg[1:].split('-'))
    if k=='q':
        for i,q in enumerate(qs):
            if a<=i<=b: print(i,q['category'],q['question'],'=>',q.get('answer',q.get('adversarial_answer')),','.join(x[1:] for x in q['evidence']))
    if k=='s':
        for s in ss:
            if a<=s['session']<=b:
                print(s['date'])
                for t in s['turns']:print(t['dia_id'][1:],t['speaker'][:2],t['text'].strip())
