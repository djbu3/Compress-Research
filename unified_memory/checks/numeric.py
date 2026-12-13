"""Verify numeric replay, excluding newly remeasured timings only."""
from lib import *
import hashlib,sys
def digest(p):
    data=p.read_bytes()
    if p.suffix=='.csv' and b'commit_us' in data.splitlines()[0]:
        a=rows(p)
        for r in a:del r['commit_us']
        data=enc(a)
    return hashlib.sha256(data).hexdigest()
targets=sorted([p for p in Path('results').iterdir() if p.is_file()]+[Path(p) for p in ['analysis/TABLES.md','inputs.json','queries.json','prompts.json','lookup.json','contexts.json','extra.json','post.json','supplement.json','data/gold.json','analysis/retrieval/contexts.json','analysis/retrieval/summary.csv','analysis/retrieval/vote_summary.csv']])
d={str(p):digest(p) for p in targets}
if '--freeze' in sys.argv:dump('checks/verified.json',d)
else:
    gold=read('checks/verified.json')
    diff=[k for k in sorted(set(d)|set(gold)) if d.get(k)!=gold.get(k)]
    assert not diff,diff
    print('Verified',len(d),'numeric and context files. New commit_us values excluded.')
