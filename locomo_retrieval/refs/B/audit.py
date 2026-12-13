"""Structural checks only. Does not generate a proposition or decide semantic support."""
import sys, json, hashlib, re
from collections import Counter
from pathlib import Path
base=Path.home()/'locomo_compaction'
counts=Counter()
for number in (48,47,49):
    qfile=base/f'offline/conv-{number}.json'
    sfile=base/f'inputs/conv-{number}.json'
    q=json.loads(qfile.read_text())
    s=json.loads(sfile.read_text())
    idx={t['dia_id'][1:]: t for r in s for t in r['turns']}
    f=Path(f'conv-{number}.txt')
    rows=f.read_text().splitlines()
    ctr=Counter()
    off=[]
    for i,(row,item) in enumerate(zip(rows,q,strict=True)):
        index,text=row.split(' ',1)
        assert int(index)==i and text and text.strip()==text
        typ=text[0] if text.startswith(('X ','N ')) else 'positive'
        assert (typ=='N')==(item['category']==5)
        ctr[typ]+=1
        if typ=='positive':
            sets=text.split(' || ')
            assert len(sets)==len(set(sets))
            ctr['alternative_questions']+=len(sets)>1
            refs=set()
            for facts in sets:
                ctr['sets']+=1
                for fact in facts.split(' | '):
                    ctr['atoms']+=1
                    ids,claim=fact.split(' ',1)
                    assert re.fullmatch('[0-9]+:[0-9]+(,[0-9]+:[0-9]+)*',ids),row
                    assert '|' not in claim and claim.strip()==claim and claim
                    for key in ids.split(','):
                        assert key in idx,key
                        refs.add('D'+key)
            if not refs.intersection(set(item['evidence'])):off.append(i)
    for p in [f,qfile,sfile]:
        print(hashlib.sha256(p.read_bytes()).hexdigest(), p.parent.name+'/'+p.name)
    print(number,len(q),len(s),len(idx),ctr)
    print('qid with no exact raw citation overlap (includes malformed raw citations)',off)
    counts.update(ctr)
print('combined',counts)
