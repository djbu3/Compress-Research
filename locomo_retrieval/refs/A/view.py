from pathlib import Path
import json,sys,collections,re
n=int(sys.argv[1])
qa=json.load(open(f'offline/conv-{n}.json'))
inp=json.load(open(f'inputs/conv-{n}.json'))
src={t['dia_id'].strip('D'):t['speaker']+' '+t['text'].strip() for s in inp for t in s['turns']}
if len(sys.argv)==2:
 print(collections.Counter(q['category'] for q in qa))
 print([(s['session'],s['date'].split(' on ')[-1],len(s['turns'])) for s in inp])
 print(next(q for q in qa if q['category']==5))
 print([t for s in inp for t in s['turns'] if len(t)>3][:2])
elif len(sys.argv)==3:
 for k,v in src.items():
  if re.search(sys.argv[2],k+' '+v,re.I):print(k,v)
else:
 seen=set()
 for i in range(int(sys.argv[2]),int(sys.argv[3])+1):
  q=qa[i]; ev=[e.strip('D') for e in q['evidence']]
  print(i,q['category'],q['question'],'=>',q.get('answer',q.get('adversarial_answer')),'@',','.join(ev))
  if q['category']!=5:
   for k in ev:
    if k not in seen:print(k,src.get(k,'???')); seen.add(k)
