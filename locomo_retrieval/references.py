"""Evaluation only. Original QA and source evidence, with independent authored interpretations."""
from support import *
import re,sys,collections
def make(c):
    lines=Path('refs',c+'.txt').read_text().strip().splitlines()
    qs=read('audit/benchmark/'+c+'.json')
    records={t['dia_id']:dict(session=s['session'],date=s['date'],**t) for s in read('audit/source/'+c+'.json') for t in s['turns']}
    assert len(lines)==len(qs),(c,len(lines),len(qs))
    lookup={};panel=[]
    for i,(s,q) in enumerate(zip(lines,qs)):
        number,s=s.strip().split(maxsplit=1)
        assert i==int(number),(c,i,number)
        item=dict(qid=i,benchmark=q,paths=[],reason='',first=None,kind='positive')
        if s.startswith('X '):
            item.update(kind='excluded',reason=s[2:])
        elif s.startswith('N '):
            assert q['category']==5,(i,s)
            src=[j for j in q['evidence'] if j in records]
            start=max((records[j]['session'] for j in src),default=len(read('audit/source/'+c+'.json')))
            item.update(kind='negative',paths=[dict(first=start,atoms=[lookup.setdefault(s[2:],len(lookup))],sources=[src])],first=start)
        else:
            assert q['category']!=5,(i,s)
            for group in re.split(r'\s*\|\|\s*',s):
                ids=[];sources=[];h=0
                for atom in re.split(r'\s*\|\s*',group):
                    turns,text=atom.split(maxsplit=1)
                    refs=['D'+a.removeprefix('D') for a in turns.split(',')]
                    assert len(text)>3 and all(x in records for x in refs),(c,i,refs,text)
                    h=max(h,max(records[x]['session'] for x in refs))
                    ids.append(lookup.setdefault(text,len(lookup)));sources.append(refs)
                item['paths'].append(dict(first=h,atoms=ids,sources=sources))
            item['first']=min(g['first'] for g in item['paths'])
        panel.append(item)
    out=dict(panel=panel,atoms=list(lookup),ref_sha256=sha(Path('refs',c+'.txt').read_bytes()))
    emit('audit/sets/'+c+'.json',out)
    if Path('parts/'+c+'.json').exists():
        emit('tasks/'+c+'.json',dict(atoms=list(lookup),records=read('parts/'+c+'.json')['records']))
    print(c,collections.Counter(q['kind'] for q in panel),len(lookup),'unique atoms',sum(len(q['paths'])>1 for q in panel),'with alternatives')
if __name__=='__main__':
    for c in sys.argv[1:]:make(c)
