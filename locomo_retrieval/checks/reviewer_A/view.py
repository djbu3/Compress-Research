"""Show every record, compressing consecutive identical report headers."""
import re,sys
from pathlib import Path
x,c,a,b=sys.argv[1:]
lastdate=''
for row in Path(f'checks/conv-{x}/{c}.txt').read_text().splitlines():
    i,rest=row.split(' ',1)
    if int(i)<int(a) or int(i)>int(b):continue
    m=re.match(r'^(\d+ [a-zA-Z]+,? \d{4}:?) (.*)$',rest)
    if m:
        date,t=m.groups()
        if lastdate!=date:print(date)
        lastdate=date
    else:
        t=rest;lastdate=''
    print(i,t)
