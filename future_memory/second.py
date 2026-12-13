"""Build an untuned reader intervention and a second consolidation run."""
from lib9 import *
c=read('results/inference.json.gz')
p=read('prompts.json')
p['examples']=p['resolve']+"""
Examples of the expected output
Earlier memory: My dog is booked for Tuesday.
Incoming turn: Move it to Thursday please.
Output: Tuesday

Earlier memory: Bea took the violin. Luis took the cello.
Incoming turn: Ask the one with the cello.
Output: Luis

Earlier memory: The blue and green folders both have maps.
Incoming turn: Which was the one with maps?
Output: UNKNOWN"""
dump('prompts2.json',p)
initial={}
for h in read('writers.json'):
    if h.endswith('n'):
        for m in ['event','atom','journal','graph']:
            initial[m+'/'+h]=c[m+'/'+h]['text']
dump('initial.json',initial)
s=Path('inference.py').read_text()
s=s[:s.index('    for s in systems:execute')]+r'''    initial=read('initial.json')
    for m in systems:
        rows=[]
        for j,h in w.items():
            if not j.endswith('n'):continue
            f=j[:3]+'f'
            assert h==w[f][:len(h)]
            extra='\n'.join(w[f][len(h):])
            x='Prior memory\n'+initial[m+'/'+j]+'\nNew dialogue\n'+extra
            rows.append((f,m,x))
        execute(rows,'again_'+m,640)
    queue=[];base=[]
    for i,r in read('incoming.json').items():
        j=r['prefix']
        views=variants(w[j])
        for s in systems:views[s]=read('cache/'+s+'/'+j+'.json')['text']
        if j.endswith('f'):
            for s in systems:views['again_'+s]=read('cache2/again_'+s+'/'+j+'.json')['text']
        for k,v in views.items():
            memory='\n'.join([v]+r['extra'])
            x='Earlier memory\n'+memory+'\nIncoming turn\n'+r['turn']
            queue.append((i+'_'+k,'examples',x))
            if k.startswith('again_'):base.append((i+'_'+k,'resolve',x))
    execute(base,'resolve',36)
    execute(queue,'examples',36)
''' + s[s.index('    log(total='):]
Path('inference2.py').write_text(s.replace("read('prompts.json')","read('prompts2.json')").replace("Path('cache')","Path('cache2')"))
