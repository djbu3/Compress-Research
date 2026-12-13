"""Show spans together with claim wording or with source snippets for selected claims."""
from table import compile_notes,read
import sys
h,m,*q=sys.argv[1:]
facts=read(h,'facts')
lines=read(h,m)
data=compile_notes(h)[m]
for j in (map(int,q) if q else sorted(data)):
 spans=data[j]
 print(facts[j-1],'=',','.join(('!' if b else '')+'+'.join(map(str,s)) for b,s in sorted(spans)))
 if q:
  for k in sorted({i for b,s in spans for i in s}):print(' ',lines[k-1])
