import json,re,sys
from pathlib import Path
def read(n):
 root=Path.home()/'locomo_compaction'
 qs=json.loads((root/f'offline/conv-{n}.json').read_text())
 ss=json.loads((root/f'inputs/conv-{n}.json').read_text())
 return qs, {t['dia_id'][1:]:(s['date'].split(' on ')[-1],t['speaker'],t['text'].strip()) for s in ss for t in s['turns']}
if __name__=='__main__':
 import shlex
 with open("C/commands.txt","a") as f:print("python3",shlex.join(sys.argv),file=f)
 n=sys.argv[1]
 qs,ts=read(n)
 mode=sys.argv[2]
 if mode=='check':
  path=Path(f'conv-{n}.txt')
  refs=path.read_text().splitlines()
  assert len(refs)==len(qs),len(refs)
  for i,(line,q) in enumerate(zip(refs,qs)):
   j,atoms=line.split(' ',1)
   assert int(j)==i, (line,i)
   if q["category"]==5:assert atoms.startswith("N "), line
   else:
    assert not atoms.startswith("N "),line
    if atoms.startswith("X "):continue
    for a in atoms.replace(" || "," | ").split(" | "):
     code,text=a.split(" ",1)
     assert text.strip() and "|" not in text
     assert all(t in ts for t in code.split(",")),line
  print(n,len(refs),"complete",sum(" X " in x for x in refs),"X",sum(" N " in x for x in refs),"N")
 elif mode=='find':
  for k,(d,s,t) in ts.items():
   if re.search(sys.argv[3],k+" "+s+" "+t,re.I):print(k,d,s,t)
 elif mode=='sessions':
  for k,(d,s,t) in ts.items():
   if k.split(':')[0] in sys.argv[3:]:print(k,d,s,t)
 else:
  printed=set()
  for i in range(int(mode),min(int(sys.argv[3])+1,len(qs))):
   q=qs[i];ev=[j.removeprefix('D') for j in q['evidence']]
   print(i, q['category'], q['question'], '=',q.get('adversarial_answer') if q['category']==5 else q.get('answer'),','.join(ev))
   if q['category']!=5 and len(sys.argv)==4:
    for k in ev:
     if k not in printed and k in ts:print(' ',k,*ts[k]);printed.add(k)
