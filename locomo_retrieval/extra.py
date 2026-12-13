"""Blind packets for the development and three-session comparisons."""
from support import *
import sys,random,string
def prepare(tag):
    c,step=tag.split('_');k=int(step)
    f=Path('extra',tag);f.mkdir(parents=True,exist_ok=True)
    part=read('parts/'+c+'.json');ref=read('audit/sets/'+c+'.json')
    atoms=sorted({a for q in ref['panel'] for g in q['paths'] if g['first']<=k for a in g['atoms']})
    (f/'facts.txt').write_text(''.join(f"{i} {ref['atoms'][a]}\n" for i,a in enumerate(atoms,1)))
    states={}
    for row in part['rows']:
        if row['session']==k:states.setdefault(tuple(row['ids']),[]).append(row['key'])
    pairs=list(states.items());random.Random('17x'+tag).shuffle(pairs)
    assert len(pairs)<=26
    key={}
    for label,(records,names) in zip(string.ascii_uppercase,pairs):
        (f/(label+'.txt')).write_text(''.join(f"{i} {part['records'][a]}\n" for i,a in enumerate(records,1)))
        key[label]=names
    emit('extra/keys/'+tag+'.json',dict(arms=key,atoms=atoms,ref_hash=ref['ref_sha256']))
    print(tag,len(atoms),len(key),sum(map(len,key.values())),sum(len(r) for r in states))
def check(tag):
    f=Path('extra',tag);letters=sorted(p.stem for p in f.glob('?.txt'))
    n=len((f/'facts.txt').read_text().splitlines())
    rows={}
    for line in (f/'labels.txt').read_text().splitlines():
        if not line.strip() or line.startswith('#'):continue
        k,*rest=line.split();assert k in letters and k not in rows,k
        count=len((f/(k+'.txt')).read_text().splitlines());rows[k]={}
        for s in rest:
            i,sets=s.split(':');i=int(i)
            assert 1<=i<=n and i not in rows[k],(k,i,s)
            groups={'yes':[],'conflict':[]}
            for g in sets.split(','):
                label='conflict' if g.startswith('!') else 'yes'
                refs=[int(j) for j in g.lstrip('!').split('+')]
                assert len(set(refs))==len(refs) and 1<=min(refs)<=max(refs)<=count,(k,i,g)
                groups[label].append(refs)
            rows[k][i]=groups
    assert set(rows)==set(letters)
    emit(f/'manual.json',rows)
    print(tag,'ok',n*len(letters),'judgments, nonempty',sum(map(len,rows.values())))
if __name__=='__main__':
    for tag in sys.argv[2:]:(prepare if sys.argv[1]=='make' else check)(tag)
