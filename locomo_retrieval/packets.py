"""Lock a manual reliability sample independently of any model scores or retrieval ranks."""
from support import *
import random,sys,collections
def go(c):
    folder=Path('checks',c);folder.mkdir(parents=True,exist_ok=True)
    refs=read('audit/sets/'+c+'.json');part=read('parts/'+c+'.json')
    selected=[]
    for typ,n in [('positive',20),('negative',4)]:
        ids=[q for q in refs['panel'] if q['kind']==typ]
        ids.sort(key=lambda q:sha(f"17|audit|{c}|{q['qid']}".encode()))
        selected.extend(ids[:n])
    items=[];facts=[]
    for q in selected:
        ids=sorted(set(a for g in q['paths'] for a in g['atoms']))
        for a in ids:
            if a not in facts:facts.append(a)
        items.append({'q':q['qid'],'kind':q['kind'],'paths':[[facts.index(a)+1 for a in g['atoms']] for g in q['paths']]})
    (folder/'facts.txt').write_text(''.join(f"{i} {refs['atoms'][a]}\n" for i,a in enumerate(facts,1)))
    end={}
    for row in part['rows']:
        if row['run'] in ('eval','raw'):end[row['arm']]=row
    samples=list(end.values());random.Random('17/'+c).shuffle(samples);assert len(samples)==6
    key={}
    for label,row in zip('ABCDEF',samples):
        key[label]=row['key']
        (folder/(label+'.txt')).write_text(''.join(f"{i} {part['records'][n]}\n" for i,n in enumerate(row['ids'],1)))
    emit('checks/keys/'+c+'.json',dict(arms=key,atoms=facts,items=items,ref_hash=refs['ref_sha256']))
    print(c,len(facts),[len(row['ids']) for row in samples])
def validate(c):
    folder=Path('checks',c)
    n=len((folder/'facts.txt').read_text().splitlines())
    limits={k:len((folder/(k+'.txt')).read_text().splitlines()) for k in 'ABCDEF'}
    rows={}
    for line in (folder/'labels.txt').read_text().splitlines():
        if not line.strip() or line.startswith('#'):continue
        k,*rest=line.split()
        if k not in limits or k in rows:raise ValueError(k)
        rows[k]={}
        for s in rest:
            i,sets=s.split(':');i=int(i)
            assert 1<=i<=n and i not in rows[k],(k,i,s)
            groups={'yes':[],'conflict':[]}
            for g in sets.split(','):
                label='conflict' if g.startswith('!') else 'yes'
                refs=[int(j) for j in g.lstrip('!').split('+')]
                assert len(set(refs))==len(refs) and 1<=min(refs)<=max(refs)<=limits[k],(k,i,g)
                groups[label].append(refs)
            rows[k][i]=groups
    assert len(rows)==6
    emit(folder/'manual.json',rows)
    print(c,'ok',n*6,'judgments, nonempty',sum(map(len,rows.values())))
if __name__=='__main__':
    for c in sys.argv[2:]:(go if sys.argv[1]=='make' else validate)(c)
