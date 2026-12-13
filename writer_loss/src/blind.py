from common import *
def packet():
    data=read('data/real.json');A=[];B=[]
    for h in TEST:
        group0=[r for r in data if r['id'].startswith(h+'-')]
        for kind,w in [('raw',A),('atom',B)]:
            keys=[(s,i) for s in group0 for i in range(len(s[kind]))]
            stable=lambda t:sha('audit211/'+kind+'/'+t[0]['id']+'/'+str(t[1]))
            for s,i in sorted(keys,key=stable)[:6]:
                if kind=='atom':
                    content='\n'.join(s['raw'])
                else:content='\n'.join(s['raw'][max(i-2,0):i])
                w.append(dict(id=s['id'],i=i,report=s['event'],target=s[kind][i],context=content))
    for k,g in [('raw',A),('atom',B)]:
        emit(f'audit/{k}.json',g)
        Path(f'audit/{k}.txt').write_text(''.join(f"#{i+1} context\n{x['context']}\nREPORT\n"+'\n'.join(x['report'])+'\nTARGET '+x['target']+'\n\n' for i,x in enumerate(g)))
if __name__=='__main__':packet()
