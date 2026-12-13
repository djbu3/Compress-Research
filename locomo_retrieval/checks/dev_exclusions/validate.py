from read_sample import base,select,read_files
import csv,collections,re
cases=list(csv.DictReader((base/'cases.tsv').open(),delimiter='\t'))
manifest=list(csv.DictReader((base/'selection.tsv').open(),delimiter='\t'))
def keys(rows):
    return {(r['conv'],int(r['qid']),r['set']) for r in rows}
assert len(cases)==len(manifest)==len(keys(cases))==72
assert keys(cases)==keys(manifest)
counts=collections.Counter()
for n in (26,30,41,50):
    c,qa,refs,source=read_files(n)
    x,sample,key=select(n)
    got=[r for r in cases if r['conv']==c]
    assert sorted(int(r['qid']) for r in got if r['set']=='X')==sorted(x)
    assert sorted(int(r['qid']) for r in got if r['set']=='positive')==sorted(sample)
    for r in got:
        if r['set']=='X':assert r['decision'] in ('clear','borderline','disagree')
        else:assert r['decision'] in ('adequate','indirect','gap','unsupported')
        assert r['note']
        for ref in r['turns'].split():
            s,turn=ref.split(':')
            l,*u=turn.split('-')
            for i in range(int(l),int(u[0] if u else l)+1):
                assert f'{s}:{i}' in source
    totals=collections.Counter(r['decision'] for r in got)
    print(c,len(got),dict(totals))
    counts.update(totals)
print('total',len(cases),dict(counts))
