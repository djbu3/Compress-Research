"""Rebuild every primary packet with the cached writer completions."""
from setup10 import histories
from memory import *
import hashlib
P=read('results/packets.json.gz');W=read('results/write.json.gz');I=read('inputs.json')
A=read('results/rejected.json');z=read('prompts.json')
M={(x['id'],x['method']):x for x in rows('results/storage.csv')}
for h,turns in histories().items():
    g={}
    for m in ('atom','event','updates'):
        w=W[m+'/'+h];assert w['sha']==hashlib.sha256(w['prompt'].encode()).hexdigest()
        assert I[h] in w['prompt'] and z[m] in w['prompt']
        g[m]=w['text'].strip()
    src,bad=build(turns,g);assert enc(bad)==enc(A[h])
    assert set(src)==set(P[h])
    for name,(mode,data) in src.items():
        b=pack(mode,data)
        assert b.hex()==P[h][name]
        assert len(b)==int(M[h,name]['bytes'])
        assert cost((mode+enc(data).decode()).encode())==int(M[h,name]['storage_tokens'])
print(len(M),'packets reconstructed from model completions, with identical sizes and bytes')
