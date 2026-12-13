"""Convert original blinded review decisions to validated machine-readable arrays."""
import json, collections, hashlib
from pathlib import Path
here=Path(__file__).parent
data=json.loads((here/'cases.json').read_text())
labels={}
for line in (here/'review.txt').read_text().splitlines():
    key,g,s,r,*notes=line.split(maxsplit=4)
    assert key in data and key not in labels,key
    evidence,targets,candidate=data[key]
    assert len(g)==1 and len(s)==len(r)==len(targets)>0 and set(g+s+r)<=set("YNU"),key
    if targets==[candidate]:
        assert g==s and r=='Y',key
    assert notes or set(g+s+r)=={'Y'},key
    labels[key]=[g,s,r,notes[0] if notes else '']
assert labels.keys()==data.keys()
(here/'labels.json').write_text(json.dumps(labels,indent=1,ensure_ascii=False)+'\n')
for key in ['cases.json','labels.json','review.txt']:
    print(key,hashlib.sha256((here/key).read_bytes()).hexdigest())
print('candidates',len(labels),'edges',sum(len(v[1]) for v in labels.values()))
for i in range(3):
    print("GSR"[i],collections.Counter(c for x in labels.values() for c in x[i]))
print('fully valid',sum(set(g+s+r)=={'Y'} for g,s,r,n in labels.values()))
print("eligible edges",sum(g==s==r=='Y' for g,ss,rr,_ in labels.values() for s,r in zip(ss,rr)))
