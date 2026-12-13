from natural.sample import *
from collections import defaultdict
def make():
    prior={i for i,*_ in f.panel()[0]}|{x['source'] for k in ['key','confirm_key'] for x in json.load(open('natural/'+k+'.json'))}
    allr=[];old=set();seen=set()
    for split in ('train_wiki','val_wiki'):
        d=json.load(open(f.C/(split+'.json')))
        for pid in f.PIDS:
            for i,x in enumerate(d.get(pid,[])):
                pair=tuple(sorted([x['h'][1],x['t'][1]]));key=f'{split}/{pid}/{i}';s=f.spans(x)
                if key in prior:old.update(pair);seen.add(norm(s[0]))
                elif s:
                    child=x['t' if pid=='P40' else 'h'][1]
                    first=x['h' if s[1] else 't'][1]
                    allr.append((pair,s[0],first,child,key))
    g=defaultdict(dict)
    for pair,text,a,b,key in sorted(allr):
        if not set(pair)&old and norm(text) not in seen and not re.search(r'\b(?:Nora|Owen)\b',text,re.I):
            g[pair][norm(text)]=text,a,b,key
    blind=[];gold=[]
    for pair,p in sorted(g.items(),key=lambda kv:f.digest('repeat8/'+str(kv[0]))):
        if len(p)!=2 or set(pair)&old or len({b for t,a,b,k in p.values()})!=1:continue
        for t,a,b,k in p.values():
            u,m,v=t.split('@');choice={'Nora':pair[0],'Owen':pair[1]}
            left='Nora' if a==pair[0] else 'Owen';right='Nora' if left=='Owen' else 'Owen'
            index=f.digest('repeat8-'+k)[:9]
            blind.append(dict(id=index,text=u+'@'+left+m+'@'+right+v))
            gold.append(dict(id=index,child='Nora' if b==pair[0] else 'Owen',source=k))
        old.update(pair)
    save('repeat_blind.json',sorted(blind,key=lambda x:x['id']))
    save('repeat_key.json',gold)
    print('new disjoint pairs',len(gold)//2)
if __name__=='__main__':make()
