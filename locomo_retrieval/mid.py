"""Post-hoc, independent of rankings and judgments. Sample a neighboring pair of nonterminal states."""
from support import *
import sys,random
root=Path("mid")
def make(c):
    ref=read('audit/sets/'+c+'.json')
    part=read('parts/'+c+'.json')
    last=max(s['session'] for s in part['rows'])
    good=[q for q in ref['panel'] if q['kind']=='positive']
    eligible=[k for k in range(3,last) if sum(q['first']==k for q in good)>=3 and sum(q['first']<k for q in good)>=18]
    k=min(eligible,key=lambda t:(abs(2*t-last),t))
    samples=[];facts=[]
    for count,subset in [(18,[q for q in good if q['first']<k]),(6,[q for q in good if q['first']==k])]:
        for q in sorted(subset,key=lambda x:sha(f"17/mid/{c}/{x['qid']}".encode()))[:count]:
            samples.append(q['qid'])
            for g in q['paths']:
                if g['first']<=k:
                    for a in g['atoms']:
                        if a not in facts:facts.append(a)
    folder=root/c;folder.mkdir(exist_ok=True,parents=True)
    (folder/'facts.txt').write_text(''.join(f"{i} {ref['atoms'][a]}\n" for i,a in enumerate(facts,1)))
    pairs={};items=sorted({r['arm'] for r in part['rows']});assert len(items)==6
    random.Random('17/mid/'+c).shuffle(items)
    for arm,name in zip(items,'ABCDEF'):
        for t,suffix in [(k-1,'1'),(k,'2')]:
            row=next(r for r in part['rows'] if r['session']==t and r['arm']==arm)
            tag=name+suffix
            pairs[tag]=row['key']
            (folder/(tag+'.txt')).write_text(''.join(f"{i} {part['records'][n]}\n" for i,n in enumerate(row['ids'],1)))
    emit(root/'keys'/(c+'.json'),dict(arms=pairs,atoms=facts,qids=samples,k=k,ref_hash=ref['ref_sha256']))
    print(c,k,len(samples),len(facts))
def check(c):
    folder=root/c;key=read(root/'keys'/(c+'.json'))
    n=len(key['atoms']);rows={}
    for line in (folder/'labels.txt').read_text().splitlines():
        if not line.strip() or line.startswith('#'):continue
        k,*rest=line.split()
        assert k in key['arms'] and k not in rows
        limit=len((folder/(k+'.txt')).read_text().splitlines())
        rows[k]={}
        for s in rest:
            i,sets=s.split(':');i=int(i)
            assert 1<=i<=n and i not in rows[k],(k,i,s)
            groups={'yes':[],'conflict':[]}
            for g in sets.split(','):
                label='conflict' if g.startswith('!') else 'yes'
                refs=[int(j) for j in g.lstrip('!').split('+')]
                assert len(set(refs))==len(refs) and 1<=min(refs)<=max(refs)<=limit,(k,i,g)
                groups[label].append(refs)
            rows[k][i]=groups
    assert len(rows)==12
    emit(folder/'manual.json',rows)
    print(c,'ok',n*12,'judgments, nonempty',sum(map(len,rows.values())))
if __name__=='__main__':
    for c in sys.argv[2:]:(make if sys.argv[1]=='make' else check)(c)
