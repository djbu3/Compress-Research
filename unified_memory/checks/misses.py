from outcomes import *
a=readmeta();g=read('data/reference.json');f=read('results/rejected.json');c=read('results/write.json.gz')
P=read('results/packets.json.gz');d={}
for (i,m),r in a.items():
    if m=='versions' and r['grade']!='sufficient':
        h=i[:3];v=decode(bytes.fromhex(P[h]['joint']))
        if h not in d:d[h]=dict(history=v['raw'],before=c['updates/'+h]['text'],dropped=f[h],after=v['versions'],tasks=[])
        d[h]['tasks'].append(g[i])
dump('data/recover.json',d);print(len(d),sum(len(z['tasks']) for z in d.values()))
