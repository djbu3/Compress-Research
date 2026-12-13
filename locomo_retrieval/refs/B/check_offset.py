"""Show reference clauses whose citations were corrected to other actual turns."""
import json,re
from pathlib import Path
base=Path.home()/'locomo_compaction'
for c in (48,47,49):
    qs=json.loads((base/f'offline/conv-{c}.json').read_text())
    idx={t['dia_id'][1:]:t for s in json.loads((base/f'inputs/conv-{c}.json').read_text()) for t in s['turns']}
    for i,(q,row) in enumerate(zip(qs,Path(f'conv-{c}.txt').read_text().splitlines(),strict=True)):
        if ' X ' in row or ' N ' in row:continue
        turns=re.findall(r'\d+:\d+',row)
        if set(q['evidence']).intersection('D'+turn for turn in turns):continue
        print(c,i,q['question'],q['evidence'])
        print(row)
        for t in dict.fromkeys(turns):
            print(t,idx[t]['speaker'],idx[t]['text'])
