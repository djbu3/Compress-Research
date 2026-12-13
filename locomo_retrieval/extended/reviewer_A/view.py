"""Show every line of an extended packet segment, displaying repeated date anchors once."""
from pathlib import Path
import re,sys
c,*args=sys.argv[1:]
for x in args:
    f,_,span=x.partition(':')
    i,k=map(int,span.split('-')) if span else (1,10000)
    print('====',c,x)
    lastdate=''
    for line in Path(f'extended/conv-{c}/{f}.txt').read_text().splitlines():
        n,txt=line.split(' ',1)
        if int(n)<i or int(n)>k:continue
        m=re.match(r'^(\d+ [a-zA-Z]+,? \d{4}:?) (.*)$',txt)
        if m:
            date,txt=m.groups()
            if lastdate!=date: print(date)
            lastdate=date
        else:lastdate=''
        print(n,txt)
