"""Side-by-side line numbers. Show all text, printing exact matching rows once."""
import sys, re, difflib
from table import read
h,m,*rest=sys.argv[1:]
lo,hi=map(int,rest or [1,1000000])
a,b=([row.split(' ',1)[1] for row in read(h,m+t)] for t in ('1','2'))
pairs=[]
for tag,i,j,k,l in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
 if tag=='equal':
  for x,y in zip(range(i,j),range(k,l)):pairs.append((x+1,y+1,a[x]))
 else:
  pairs.extend((x+1,'-',a[x]) for x in range(i,j))
  pairs.extend(('-',y+1,b[y]) for y in range(k,l))
print('PAIR',m,'count',len(pairs),'packets',len(a),len(b))
lastdate=None
for x,y,row in pairs[lo-1:hi]:
 r=re.match(r'(\d{1,2} [A-Z][a-z]+, \d{4}):? (.*)$',row)
 if r:
  date,row=r.groups()
  if date!=lastdate:print('###',date)
  lastdate=date
 else:lastdate=None
 print(f'{x:>3} {y:>3}',row)
