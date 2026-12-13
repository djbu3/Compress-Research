"""Manual review display. Optional memory ID after history number shows saved spans in full."""
from pathlib import Path
import sys
c=sys.argv[1]
p=Path('extended/conv-'+c)
def read(name):
    return dict(row.split(' ',1) for row in (p/(name+'.txt')).read_text().splitlines())
facts=read("facts")
labels={m:dict(pair.split(':',1) for pair in pairs.split()) for m,pairs in read('labels').items()}
if len(sys.argv)==2:
    print('Claim' .ljust(5),'Text'.ljust(75),' A | B | C | D | E | F')
    for i,t in facts.items():
        print(i.ljust(5),t.ljust(75),' | '.join(row.get(i,'-') for row in labels.values()))
else:
    m=sys.argv[2]
    lines=read(m)
    for i in sys.argv[3:]:
        print(i,facts[i],labels[m].get(i,'-'))
        for n in sorted(set(int(num) for terms in labels[m].get(i,'').split(',') for num in terms.lstrip('!').split('+') if num)):
            print(n,lines[str(n)])
