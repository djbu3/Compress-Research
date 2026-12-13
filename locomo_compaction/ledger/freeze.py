"""Assemble and check every frozen fact against canonical text-only input, outside construction."""
import json,re,sys,collections,hashlib
from frame import load,frame,order,ROOT,OUT
def digest(o):return hashlib.sha256(o).hexdigest()
data=load()
p=OUT/'authored.txt'
plan=p.read_text().splitlines()
ledger={}
flags=collections.Counter()
for entry in plan:
    if entry.startswith('['):
        name="conv-"+entry.strip('[]')
        assert name in data and name not in ledger
        ledger[name]=[]
        sessions={s['session']:(h,s) for h,s in frame(data[name])}
        continue
    ids,tag,text=entry.split(' ',2)
    n,turns=ids.split(':')
    n=int(n)
    h,s=sessions[n]
    lookup={t['dia_id']:t for t in s['turns']}
    source=[f'D{n}:{i}' for i in turns.split(',')]
    primary=lookup[source[0]]
    ranks=[[t['dia_id'] for t in bucket].index(source[0])+1 for bucket in order(name,s)]
    assert min(ranks)<=5,(name,source,ranks)
    assert text.endswith('.') and primary['speaker'] in text,(name,source,text)
    assert len(set(source))==len(source)
    assert not any(x['source'][0]==source[0] for x in ledger[name])
    rec=dict(session=n,id=f"{name}-{source[0]}",source=source,text=text,flags=tag.split(','),
             quote=primary['text'],speaker=primary['speaker'],reported_at=s['date'],
             stratum=['early','middle','late'][h],ranks=ranks,
             source_spans=[dict(lookup[d]) for d in source])
    flags.update(rec['flags'])
    ledger[name].append(rec)
assert set(ledger)==set(data)
files={}
for name,rows in ledger.items():
    assert len(rows)==18 and len({r['text'] for r in rows})==18
    assert [r['session'] for r in rows]==[s['session'] for h,s in frame(data[name]) for _ in range(3)]
    assert {'temporal','modality'}<={x for r in rows for x in r['flags']}
    files[OUT/f'{name}.json']=(json.dumps(rows,indent=2,ensure_ascii=False)+'\n').encode()
all_paths=[p,OUT/'freeze.py',OUT/'frame.py']+[ROOT/f'inputs/{c}.json' for c in data]
sha={str(f.relative_to(ROOT)):digest(f.read_bytes()) for f in all_paths}
sha.update({str(f.relative_to(ROOT)):digest(v) for f,v in files.items()})
meta={'source':'Text only, conversation turns and dates','sha256':sha,'unit':'atomic assertion, 1/18 per conversation','flag_counts':dict(flags)}
files[OUT/'freeze.json']=(json.dumps(meta,indent=2,ensure_ascii=False)+'\n').encode()
assert sys.argv[1:] in (['--freeze'],['--check'])
for f,v in files.items():
    if sys.argv[1]=='--freeze':
        with open(f,'xb') as w:w.write(v)
    else:
        assert f.read_bytes()==v,f
print('Passed',len(ledger),'conversations x 18 targets, 6 per third.',dict(flags))
