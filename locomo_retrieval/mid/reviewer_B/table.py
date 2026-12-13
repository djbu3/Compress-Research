"""Display packets in order, removing only repeated date headers. Combine handwritten span notes."""
import re,sys,pathlib
def read(h,p):
 lines=pathlib.Path(f'conv-{h}/{p}.txt').read_text().splitlines()
 assert all(int(row.split()[0])==i for i,row in enumerate(lines,1))
 return lines
def show(h,p,*rng):
 lo,hi=map(int,rng or (1,100000));prev=None
 for row in read(h,p)[lo-1:hi]:
  m=re.match(r'(\d+) (\d{1,2} [A-Z][a-z]+, \d{4}):? (.*)$',row)
  if not m:print(row);continue
  n,d,body=m.groups()
  if d!=prev:print('###',d);prev=d
  print(n,body)
def compile_notes(h,write=False):
 data={p.stem:{} for p in sorted(pathlib.Path(f'conv-{h}').glob('[A-F][12].txt'))}
 facts=read(h,'facts')
 for r in pathlib.Path(f'reviewer_B/{h}.txt').read_text().splitlines():
  if not r.strip() or r.startswith('#'):continue
  m,*entries=r.split()
  for part in entries:
   qs,numbers=part.split(':')
   for qi in qs.split(','):
    q=int(qi)
    assert 1<=q<=len(facts)
    spans=data[m].setdefault(q,set())
    for group in numbers.split(','):
     deletion=group.startswith('-')
     if deletion:group=group[1:]
     isneg=group.startswith('!')
     span=tuple(sorted(int(i) for i in group.strip('!').split('+')))
     assert len(set(span))==len(span)
     if deletion:spans.remove((isneg,span))
     else:spans.add((isneg,span))
 out=[]
 for m in data:
  n=len(read(h,m));total=0;entries=[]
  for q in sorted(data[m]):
   pieces=[]
   for isneg,span in sorted(data[m][q]):
    assert 1<=min(span)<=max(span)<=n,(q,m,span)
    if any(b==isneg and set(s)<set(span) for b,s in data[m][q]):print('redundant',q,m,span);continue
    pieces.append(('!' if isneg else '')+'+'.join(map(str,span)))
   if pieces:
    entries.append(str(q)+':'+','.join(pieces))
    total+=len(pieces)
  out.append(' '.join([m]+entries))
  print(m,len(entries),total)
 if write:pathlib.Path(f'conv-{h}/labels.txt').write_text('\n'.join(out)+'\n')
 return data
def audit(h,m,*rng):
 data=compile_notes(h);facts=read(h,'facts')
 lo,hi=map(int,rng or [1,len(facts)])
 for j in range(lo,hi+1):
  if not data[m].get(j):print(facts[j-1])
if __name__=='__main__':
 h,p,*rng=sys.argv[1:]
 if p in ('compile','write'):compile_notes(h,p=='write')
 elif p=='audit':audit(h,*rng)
 else:show(h,p,*rng)
