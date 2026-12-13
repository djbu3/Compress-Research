import csv, collections
from pathlib import Path
from select_sample import packet
here=Path(__file__).parent
rows=list(csv.DictReader((here/'judgments.tsv').read_text().splitlines(), delimiter='\t'))
expected=[]
for n in (42,43,44):
    name=f'conv-{n}'
    eligible,*_=packet(name)
    expected.extend((name,q,digest) for digest,q in eligible[:10])
    print(name,len(eligible),collections.Counter(x['assessment'] for x in rows if x['history']==name))
assert [(x['history'],int(x['qid'])) for x in rows]==[(name,q) for name,q,digest in expected]
print('Total',len(rows),collections.Counter(x['assessment'] for x in rows))
(here/'sample.tsv').write_text('history\tqid\tsha256\n'+''.join(f'{n}\t{q}\t{h}\n' for n,q,h in expected))
