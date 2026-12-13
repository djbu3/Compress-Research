"""Summarize locked answer-length sensitivity, failures and abstentions."""
import csv,json,statistics
from collections import Counter
from pathlib import Path
from summarize import write
from numpy import quantile
from statistics import mean
def summarize():
    rows=[]
    for file in sorted(Path('qa/eval').glob('conv-*/*.jsonl')):
        rows.extend(json.loads(x) for x in file.read_text().splitlines())
    assert len(rows)==7445 and all(r['max_tokens']==192 for r in rows)
    brief=[]
    for track,arm in sorted({(r['track'],r['arm']) for r in rows}):
        src=[r for r in rows if r['track']==track and r['arm']==arm]
        filtered=[r for r in src if int(r['category'])<5]
        assert len(src)==1489 and len(filtered)==1155
        def abstain(r):
            return any(s in r['prediction'].lower() for s in ('not mentioned','no information available'))
        def macro(func):
            return mean(mean(func(r) for r in filtered if r['conv']==c) for c in sorted({r['conv'] for r in filtered}))*100
        result=dict(track=track,arm=arm,raw14=macro(lambda r:r['score']),censor64=macro(lambda r:r['score'] if r['out_tokens']<=64 else 0),over64_14=sum(r['out_tokens']>64 for r in filtered),
            abstain14=sum(map(abstain,filtered)),length_errors=sum(r['error']=='length' for r in src),other_errors=sum(r['error'] not in (None,'length','') for r in src),
            attempt14=sum(not abstain(r) and not r['error'] for r in filtered),
            latency50=quantile([r['seconds'] for r in src],0.5),latency95=quantile([r['seconds'] for r in src],0.95))
        brief.append(result)
    write('qa/eval/diagnostics.csv',brief)
    print(Path('qa/eval/diagnostics.csv').read_text())
    print('reader totals',len(rows),sum(r['in_tokens'] for r in rows),sum(r['out_tokens'] for r in rows),Counter(r['error'] for r in rows))
    calls=list(csv.DictReader(open('eval/usage.csv')))
    for key in ('all','sent'):
        panel=[r for r in calls if key=='all' or r['shared']=='False']
        print('writer',key,len(panel),*[sum(int(r[m]) for r in panel) for m in ('in_tokens','out_tokens')],Counter(r['kind'] for r in panel))
if __name__=='__main__':summarize()
