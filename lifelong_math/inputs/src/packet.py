from common import *
import random
def prepare(h,versions):
    path=Path('panels',h);path.mkdir(parents=True,exist_ok=True)
    ref=read(BASE/'audit/sets'/f'conv-{h}.json')
    states=[read(f'snap/{h}/{name}_all.json') for name in versions]
    k=states[0]['step'];assert all(s['step']==k for s in states)
    a=sorted({a for q in ref['panel'] for g in q['paths'] if g['first']<=k for a in g['atoms']})
    rng=random.Random('discovery/'+h);rng.shuffle(states);rng.shuffle(a)
    labels={};(path/'facts.txt').write_text(''.join(f"{j+1} {ref['atoms'][i]}\n" for j,i in enumerate(a)))
    for letter,r in zip('ABCD',states):
        labels[letter]=r['arm'];(path/(letter+'.txt')).write_text(''.join(f'{i+1} {line}\n' for i,line in enumerate(r['records'])))
    emit(f'keys/{h}.json',dict(arms=labels,atoms=a,ref=ref['ref_sha256']))
    log(h,len(a),[len(r['records']) for r in states])
def validate(h):
    p=Path('panels',h);key=read('keys/'+h+'.json')
    ref=read(BASE/'audit/sets'/f'conv-{h}.json')
    assert ref['ref_sha256']==key['ref']
    assert (p/'facts.txt').read_text().splitlines()==[f"{j+1} {ref['atoms'][i]}" for j,i in enumerate(key['atoms'])]
    for tag,arm in key['arms'].items():
        rec=read(f'snap/{h}/{arm}.json')['records']
        assert (p/(tag+'.txt')).read_text().splitlines()==[f'{j+1} {line}' for j,line in enumerate(rec)]
        out={}
        for line in (p/(tag+'.labels')).read_text().splitlines():
            for it in line.split('#')[0].split():
                i,rest=it.split(':');i=int(i);assert 1<=i<=len(key['atoms'])
                a=key['atoms'][i-1];assert a not in out,(h,tag,i)
                out[a]=[[],[]]
                for g in rest.split(','):
                    group=list(map(int,g.lstrip('!').split('+')))
                    assert min(group)>=1 and max(group)<=len(rec) and len(set(group))==len(group),(h,tag,i,g)
                    out[a][int(g.startswith('!'))].append(sorted(group))
        emit(f'review/{h}/{arm}.json',out)
        print(h,tag,len(out),'of',len(key['atoms']))
if __name__=='__main__':
    for h in ids(sys.argv[2]):
        if sys.argv[1]=='prep':prepare(h,sys.argv[3].split(','))
        else:validate(h)
