"""Lightweight checks without requiring a copy of Taskmaster."""
from screen import *
from collections import Counter
h=json.loads((HERE/'histories.json').read_text())
q=json.loads((HERE/'test.json').read_text())
p=list(csv.DictReader(open(HERE/'provenance.csv')))
assert len(p)==len(h)==len(q)==len(set(x['id'] for x in h))==24
assert len(set(r['conversation_id'] for r in p)-excluded)==24
for r,d,y in zip(p,h,q):
    assert r['id']==d['id']==y['history']==y['id'][:-1]
    assert int(r['incoming_index0'])==len(d['turns']) and int(r['start0'])==0
    assert y['turn'].startswith('User: ') and y['target'].lower()!=y['new'].lower()
    assert y['paths'] and all(z and z==sorted(set(z)) and min(z)>=0 and max(z)<len(d['turns']) for z in y['paths'])
    assert (r['file']=='woz-dialogs.json' or int(r['row0'])%2==1)
print('sources',Counter(r['file'] for r in p))
print('domains',Counter(r['instruction_id'].split('-')[0] for r in p))
a=[len(x['turns']) for x in h]
print('turns',sum(a),min(a),max(a),'paths',sum(len(x['paths']) for x in q),'multiple',sum(len(x['paths'])>1 for x in q))
for path in ('histories.json','test.json'):print(hashlib.sha256((HERE/path).read_bytes()).hexdigest(),path)
