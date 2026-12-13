"""Post-hoc context composition, control invariants and sampled exact serialization."""
import csv,json,statistics
from collections import defaultdict
from tokenizers import Tokenizer
from projection import ROOT,TOKENIZER,TOKENIZER_SHA,verify,sha
from ce_policies import ARMS,base
from ce_apply import outdir
from score import table
verify(TOKENIZER,TOKENIZER_SHA)
tok=Tokenizer.from_file(str(TOKENIZER))
eligible={r['case'] for r in map(json.loads,(ROOT/'offline/test.jsonl').read_text().splitlines()) if not r['abstain']}
data=defaultdict(list)
checks=0
overflows=0
max_records=0
all_cases=set()
with (base/'candidates.jsonl').open() as items,(outdir/'traces.jsonl').open() as fp:
    for src,row in zip(map(json.loads,items),map(json.loads,fp),strict=True):
        i=row['case']
        assert src['case']==i and i not in all_cases
        all_cases.add(i)
        for m,y in row['methods'].items():
            ids=y['ranked']
            assert len(ids)==len(set(ids))
            assert [src['cells'][str(j)][1] for j in ids]==y['loc']
            for point,(n,cost) in y['points'].items():
                assert n<len(ids)<=96
                max_records=max(n,max_records)
                if point[0]=='k':assert n==int(point[1:])
                if point[0]=='t':assert cost<=int(point[1:])
                if i in (12,13,384,498,499):
                    text=''.join(src['cells'][str(j)][0] for j in ids[:n])
                    assert len(tok.encode(text,add_special_tokens=False).ids)==cost
                    checks+=1
                    if point=='t256':assert sha(text)==y['t256_sha']
                    if point[0]=='t':
                        more=text+src['cells'][str(ids[n])][0]
                        assert len(tok.encode(more,add_special_tokens=False).ids)>int(point[1:])
                        overflows+=1
                if i not in eligible:continue
                sessions=len({s for s,t,part,parts in y['loc'][:n]})
                messages=len({(s,t) for s,t,part,parts in y['loc'][:n]})
                data[m,point].append((n,sessions,messages))
assert len(all_cases)==488 and len(data)==99 and all(len(x)==459 for x in data.values())
res=[]
for (m,p),x in data.items():
    a,b,c=zip(*x)
    res.append(dict(method=m,point=p,n=len(a),chunks=statistics.fmean(a),distinct_sessions=statistics.fmean(b),
                    distinct_messages=statistics.fmean(c),single_session_share=statistics.fmean(z==1 for z in b)))
table(outdir/'ce_composition.csv',res)
print('cases',len(all_cases),'points',len(all_cases)*len(data),'retokenized',checks,'next_overflow',overflows,
      'max_returned_records',max_records)
