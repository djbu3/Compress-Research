"""Evaluation after generation. Exposes only the session report and typed claims."""
from common import *
for key in sys.argv[1:]:
    data=read('jobs/'+key+'_truth.json')
    tasks=[]
    for i,d in enumerate(data):
        sample=read(f'writers2/event/conv-{key}/{i+1:03}.json')
        report=sample['text'].strip().splitlines()
        if sample['reason']!='stop':report=report[:-1]
        report=[re.sub(r'^\s*(?:[-•*]|\d+[.)])\s*','',t).strip() for t in report]
        tasks.append(dict(id=d['id'],facts=d['facts'],turns=[],event=[d['date']+' '+t for t in report if len(t)>5]))
    emit('jobs/'+key+'.json',tasks)
