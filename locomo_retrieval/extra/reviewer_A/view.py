"""Render every numbered record, align exact consecutive matches between packets."""
from pathlib import Path
import re,sys,difflib
def read(f):
    a=Path(f'extra/conv-26_{c}/{f}.txt').read_text().splitlines()
    assert [int(t.split(' ',1)[0]) for t in a]==list(range(1,len(a)+1))
    return [s.split(' ',1)[1] for s in a]
def show(prefix,txt):
    global lastdate
    m=re.match(r'^(\d+ [a-zA-Z]+,? \d{4}:?) (.*)$',txt)
    if m:
        date,txt=m.groups()
        if lastdate!=date:print(date)
        lastdate=date
    else:lastdate=''
    print(prefix,txt)
c,*args=sys.argv[1:]
for x in args:
    f,_,span=x.partition(':')
    i,k=map(int,span.split('-')) if span else (1,10000)
    print('====',c,x)
    lastdate=''
    if f=='facts' or len(f)==1:
        for n,txt in enumerate(read(f),1):
            if i<=n<=k:show(n,txt)
    else:
        l,r=map(read,f)
        for op,a,b,u,v in difflib.SequenceMatcher(None,l,r,autojunk=False).get_opcodes():
            for j in range(a,b):
                if i<=j+1<=k:show(f[0]+str(j+1)+(f[1]+str(j-a+u+1) if op=='equal' else ''),l[j])
            if op!='equal' and i<=min(a+1,len(l))<=k:
                for j in range(u,v):show(f[1]+str(j+1),r[j])
