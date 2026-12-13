"""Post hoc evidence origin at each endpoint. No relabeling or inference."""
import json,csv
from collections import Counter
from pathlib import Path
from common import count
from construct import date,line
from summarize import write

def inspect():
    positive=[r for r in csv.DictReader(open('blind/eval/fact_audit.csv')) if r['endpoint']=='True' and r['label']=='E']
    out=[];link=[]
    for folder in sorted(Path('eval').glob('conv-*/*_*')):
        if not folder.is_dir():continue
        conv=folder.parent.name;arm,track=folder.name.split('_')
        turns={t['dia_id']:date(s)+' '+line(t) for s in json.loads(Path('inputs',conv+'.json').read_text()) for t in s['turns']}
        source=set()
        for p in sorted(folder.glob('*.json')):
            r=json.loads(p.read_text())
            source.update(turns[k] for k in r.get('source_fallback',[]))
        records=r['memory'].splitlines()
        flags=[s in source for s in records]
        assert len(flags)==r['records']
        subset=[x for x in positive if (x['conv'],x['track'],x['arm'])==(conv,track,arm)]
        for x in subset:
            indices=list(map(int,x['line_numbers'].split('+')))
            is_copy=[flags[i-1] for i in indices]
            assert r['memory_hash']==x['memory_sha256']
            link.append(dict(conv=conv,track=track,arm=arm,fact=x['fact_id'],refs=x['line_numbers'],
                          evidence='source_only' if all(is_copy) else 'mixed' if any(is_copy) else 'other_only'))
        out.append(dict(conv=conv,arm=arm,track=track,lines=len(flags),source_lines=sum(flags),tokens=r['tokens'],
            source_tokens=sum(count(s+'\n') for s in records if s in source)))
    write('eval/source_matches.csv',out);write('eval/positive_evidence.csv',link)
    for k in sorted({(row['track'],row['arm']) for row in out}):
        match=lambda rows:[r for r in rows if (r['track'],r['arm'])==k]
        print(k,{m:sum(r[m] for r in match(out)) for m in ['source_lines','lines','source_tokens','tokens']},
              Counter(r['evidence'] for r in match(link)))
if __name__=='__main__':inspect()
