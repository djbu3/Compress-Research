import re,sys,pathlib
hist,packet,*rng=sys.argv[1:]
lo,hi=map(int,rng or (1,100000))
prev=None
for row in pathlib.Path(f'conv-{hist}/{packet}.txt').read_text().splitlines():
 i=int(row.split()[0])
 if not lo<=i<=hi:continue
 m=re.match(r'(\d+) (\d{1,2} [A-Z][a-z]+, \d{4}):? (.*)$',row)
 if not m:print(row);continue
 n,d,body=m.groups()
 if d!=prev:print('###',d);prev=d
 print(n,body)
