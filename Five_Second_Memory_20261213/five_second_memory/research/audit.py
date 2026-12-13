"""Reconstruct prefixes from existing top-20 traces. No ranking code or model calls."""
import bench,world,store,hashlib
from pathlib import Path
from collections import defaultdict
from itertools import chain
from packing.codecs_impl import groups,show,interpret
from time import perf_counter
def verify():
    start=perf_counter();s=bench.read('scores/hidden/lock.json')
    signed=sorted([*Path('.').glob('*.py'),*Path('neural').glob('*.py'),Path('packing/codecs_impl.py'),Path('order/pairs.py'),Path('neural/weights.sha256'),Path('FINAL-LOCK.md'),Path('PROTOCOL.md')])
    assert s['sig']==bench.sha(b''.join(f.read_bytes() for f in signed))
    assert s['sig']==Path('scores/hidden/DONE').read_text()
    freeze=bench.read('transfer/freeze.json')['config']
    for f,d in freeze['files'].items():assert hashlib.sha256((Path('transfer')/f).read_bytes()).hexdigest()==d
    n=0;prefix=0
    for p in range(6):
        allrows=defaultdict(dict)
        for k in s['methods']:
            if k=='mirror':continue
            file=bench.gz(f"scores/hidden/{p}_{k.replace(':','-')}.gz")
            for r in file['rows']:allrows[r['seed']][k]=r
        for seed,h in bench.block('final',p,True):
            obs,q=world.make(seed,h);facts=list(chain.from_iterable(obs))
            cache={}
            for k,r in allrows[seed].items():
                mode=k.split(':')[1] if k.startswith(('base:','pack:')) else 'atomic'
                if mode not in cache:
                    fs=facts if mode=='raw' else list(dict.fromkeys(facts))
                    if mode=='latest':
                        dates=defaultdict(str)
                        for u in fs:dates[u[:2]]=max(dates[u[:2]],u[3])
                        fs=list({u[:2]:u for u in fs if u[3]==dates[u[:2]]}.values())
                        # Slot order follows first occurrence of the key
                        fs=[dict((u[:2],u) for u in fs)[v] for v in dict.fromkeys(u[:2] for u in facts)]
                    g=groups('table' if mode=='split' else mode,fs)
                    docs=[show(mode,y) for y in g]
                    assert [interpret(mode,d) for d in docs]==g
                    cache[mode]=docs,g,[store.count(d) for d in docs]
                docs,g,c=cache[mode]
                for z,(_,cat,paths,_) in zip(r['items'],q,strict=True):
                    assert z['cat']==cat
                    chosen=z['top'];assert len(set(chosen))==20
                    cost=0;seen=set();first=999;at80='';need=10**7
                    for i,j in enumerate(chosen,1):
                        cost+=c[j];seen.update(g[j])
                        if cost<=80:at80+=docs[j]
                        if first==999 and any(all(u in seen for u in path) for path in paths):
                            first=i;need=cost
                    assert cost>256
                    assert z['spent']==store.count(at80)
                    for b in bench.B:assert z['b'+str(b)]==int(need<=b)
                    for j in bench.K:assert z['k'+str(j)]==int(first<=j)
                    n+=1;prefix+=len(at80)
        print('group',p,n,'items verified')
    print('PASS',n,'items',prefix,'printed characters at 80',round(perf_counter()-start,2),'s')
if __name__=='__main__':verify()
