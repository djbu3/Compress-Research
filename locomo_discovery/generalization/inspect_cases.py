"""Read sampled questions and annotated source evidence for manual fact authoring only."""
import argparse, json
from projection import SOURCE, read_case, spans, ROOT
p=argparse.ArgumentParser()
p.add_argument('cases',type=int,nargs='*')
p.add_argument('--context',type=int,default=0)
p.add_argument('--limit',type=int,default=450)
a=p.parse_args()
ix={r['case']:r for r in spans('test')}
gold={r['case']:r for r in map(json.loads,(ROOT/'offline/test.jsonl').open())}
sample=[r['case'] for r in json.loads((ROOT/'offline/sample.json').read_text())]
assert set(a.cases)<=set(sample)
with SOURCE.open('rb') as f:
    for i in a.cases or sample:
        h,q=read_case(f,ix[i])
        r=gold[i]
        print('\n',i,r['category'],r['question_date'],q,r['targets'])
        for s in r['targets']:
            d,t=h[s]
            marks={k for j,k in r['marked'] if j==s}
            for k,(role,text) in enumerate(t):
                if not marks or any(abs(j-k)<=a.context for j in marks):
                    cut=text[:a.limit]
                    if len(text)>a.limit: cut+=' [+%d]'%(len(text)-a.limit)
                    print('*' if k in marks else '-',f'{s}.{k}',d,role,cut)
