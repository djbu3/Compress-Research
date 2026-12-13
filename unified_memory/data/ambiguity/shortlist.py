import json,re
from pathlib import Path
X=json.loads((Path.home()/'.cache/future9/self-dialogs.json').read_bytes())
if __name__ == '__main__':
 for item in ['coffee','pizza','movie','restaurant','auto']:
  ll=[]
  for i in range(0,len(X),2):
    d=X[i]
    if i in {3370,6512,6170,1458,4746} or not d['instruction_id'].startswith(item):continue
    t=d['utterances']
    a=[(j,z['text']) for j,z in enumerate(t) if re.search(r'\b(both|first one|second one|the other|respectively|the first|the second|two drinks|one of each|other one)\b',z['text'],re.I)]
    if a: ll.append((i,max(a,key=lambda z:len(z[1]))))
  print(item,len(ll))
  for x in sorted(ll,key=lambda z:-len(z[1][1]))[:27 if item in ['pizza','coffee'] else 6]:print(*x)
