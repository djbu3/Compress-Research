from pathlib import Path
from collections import Counter
import json,re,sys,shutil
n=int(sys.argv[1]); here=Path(__file__).resolve().parent
qa=json.load(open(f'offline/conv-{n}.json'))
src={t['dia_id'][1:]:t for s in json.load(open(f'inputs/conv-{n}.json')) for t in s['turns']}
path=here/f'{n}.txt'
lines=path.read_text().splitlines()
assert len(qa)==len(lines),(n,len(qa),len(lines))
counts=Counter(); alt=atoms=0
for i,(q,line) in enumerate(zip(qa,lines)):
 key,body=line.split(' ',1)
 assert int(key)==i,line
 assert (q['category']==5)==body.startswith('N '),line
 if body[:2] in ('X ','N '):
  counts[body[0]]+=1;continue
 counts['eligible']+=1
 alt+=int(' || ' in body)
 for group in body.split(' || '):
  for atom in group.split(' | '):
   ids,txt=atom.split(' ',1);atoms+=1
   assert all(k in src for k in ids.split(',')),atom
   assert txt.strip()==txt and len(txt)>5 and '|' not in txt,atom
   assert re.search({42:'Joanna|Nate',43:'Tim|John',44:'Audrey|Andrew'}[n],txt),atom
print(n,counts,alt,atoms)
if '--copy' in sys.argv:
 out=here.parent/f'conv-{n}.txt'
 if out.exists(): assert out.read_bytes()==path.read_bytes()
 else: shutil.copyfile(path,out)
