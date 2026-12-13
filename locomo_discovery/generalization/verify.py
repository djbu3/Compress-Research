"""Audit every trace and independently reconstruct costs on fixed first-/last-split samples."""
import csv
from collections import Counter
import json
from pathlib import Path
from tokenizers import Tokenizer
from projection import TOKENIZER,TOKENIZER_SHA,SOURCE,SOURCE_SHA,verify,sha,spans,read_case,ROOT
from retriever import records,CONTROLS,K,CAPS,POLICIES


def check(split,name,tokenizer):
    folder=ROOT/'runs'/name
    offsets={s['case']:s for s in spans(split)}
    examples=sorted(offsets)[:2]+sorted(offsets)[-2:]
    gold={x['case']:x for x in map(json.loads,(ROOT/'offline'/f'{split}.jsonl').read_text().splitlines())}
    validated=Counter()
    seen=set()
    with (folder/'traces.jsonl').open() as traces, SOURCE.open('rb') as stream:
        for raw in traces:
            r=json.loads(raw)
            i=r['case']
            p=r['policy']
            assert i in offsets and (i,p) not in seen
            seen.add((i,p))
            validated['rows']+=1
            assert set(CONTROLS)==set(r['methods'])
            if i in examples:
                h,q=read_case(stream,offsets[i])
                rows=list(records(h,p,tokenizer))
                assert len(rows)==r['records']
                assert sum(len(z.text.encode()) for z in rows)==r['bytes']
            for m,method in r['methods'].items():
                ids=method['ranked']
                assert len(method['loc'])==len(ids)==len(set(ids))
                assert all(0<=j<r['records'] for j in ids)
                assert all(0<=s<gold[i]['sessions'] and t>=0 and 0<=part<parts for s,t,part,parts in method['loc'])
                assert set(method['points'])=={f't{x}' for x in CAPS}|{f'k{x}' for x in K}
                if i in examples:
                    ordered=[rows[j] for j in ids]
                    assert [list(z.loc) for z in ordered]==method['loc']
                for point,(n,cost) in method['points'].items():
                    assert n<=len(ids)
                    if point[0]=='k':
                        assert n==min(int(point[1:]),r['records'])
                    else:
                        assert cost<=int(point[1:])
                    validated['budget_points']+=1
                    if i not in examples:continue
                    full=''.join(x.text for x in ordered[:n])
                    assert len(tokenizer.encode(full,add_special_tokens=False).ids)==cost
                    if point=='t256':
                        assert sha(full)==method['t256_sha']
                    if point.startswith('t') and n<r['records']:
                        nxt=full+ordered[n].text
                        assert len(tokenizer.encode(nxt,add_special_tokens=False).ids)>int(point[1:])
                        validated['next_overflow']+=1
                    validated['retokenized']+=1
    assert seen=={(i,p) for i in offsets for p in POLICIES}
    with (folder/'per_query.csv').open() as f:
        n=0
        for x in csv.DictReader(f):
            n+=1
            assert not gold[int(x['case'])]['abstain']
            assert int(x['all'])<=float(x['partial'])<=int(x['any'])
            assert int(x['joint'])<=int(x['marked_all'])<=float(x['marked_partial'])
            assert int(x['joint'])==int(x['all'])*int(x['marked_all'])
        assert n==sum(not x['abstain'] for x in gold.values())*len(POLICIES)*len(CONTROLS)*(len(CAPS)+len(K))
        validated['scored_points']=n
    print(name,dict(validated),'retokenized cases',examples)


if __name__=='__main__':
    verify(SOURCE,SOURCE_SHA)
    verify(TOKENIZER,TOKENIZER_SHA)
    tok=Tokenizer.from_file(str(TOKENIZER))
    check('dev','dev_frozen',tok)
    check('test','test',tok)
