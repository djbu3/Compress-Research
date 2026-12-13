"""Frozen selection from the Taskmaster-2 release. See README for credit."""
from sample import data,speech,json,Path
import csv
selected={'flights':[2200,1346,1668,64,105,352], 'hotels':[491,906,1188,1448,1752,1816], 'music':[17,71,508], 'sports':[750,238,1170]}
records=[];source=[]
for domain,indices in selected.items():
    items=data(domain)
    for idx in indices:
        d=items[idx];h=speech(d)
        ident=f't{len(records)+1:02d}'
        assert all(x.startswith(('User: ','Assistant: ')) for x in h)
        assert 12<=len(h)<=32
        records.append(dict(id=ident,turns=h))
        source.append([ident,domain,idx,d['conversation_id'],len(h)])
assert len(records)==18 and len({r[-2] for r in source})==18
s=json.dumps(records,ensure_ascii=False,indent=2)+'\n'
out=Path('histories.json')
if out.exists():assert out.read_text()==s
else:out.write_text(s)
with open('source.csv','w') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['id','domain','index','conversation_id','turns']);w.writerows(source)
print(len(records),sum(s[-1] for s in source))
