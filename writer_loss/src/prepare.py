"""Prepare session-only model prompts, no questions or labels for real data."""
from common import *
import memory
D=Path(os.environ['ORIGIN'])
def real():
    out=[];tasks=[]
    for h in DEV+TEST:
        for s in read(D/f'sources/conv-{h}.json'):
            i=s['session'];u=f'{h}-{i:03}'
            w={m:read(D/f'writers2/{m}/conv-{h}/{i:03}.json') for m in ['event','atom']}
            e,a=[memory.generated(s,w[m]) for m in ['event','atom']]
            turns=[dict(speaker=t['speaker'],text=t['text']) for t in s['turns']]
            raw=memory.raw_session(s)
            rec=dict(id=u,session=i,date=s['date'],turns=turns,raw=raw,event=e,atom=a)
            out.append(rec)
            tasks.append(dict(id=u,turns=turns,event=e,atom=a))
    emit('data/real.json',out)
    emit('gpu/jobs/real.json',tasks)
    print(len(tasks),sum(len(s['turns']) for s in tasks),sum(len(s['atom']) for s in tasks))
if __name__=='__main__':real()
