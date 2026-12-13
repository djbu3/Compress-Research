from setup10 import *
import random
h=histories();items=[];gold={};queries={}
for d in domains:
    for z in read('data/'+d+'/test.json'):
        i=z['id'];hd=z['history']
        gold[i]=z
        queries[i]=dict(history=hd,turn=z['turn'])
        if z.get('clarify'):queries[i[:-1]+'z']=dict(history=hd,turn=z['turn']+'\nClarification '+z['clarify'])
        items.append(dict(id=i,history=h[hd],incoming=z['turn']))
assert len(gold)==92 and len(queries)==108
random.Random(8101).shuffle(items)
dump('queries.json',queries)
dump('data/reference.json',gold)
for d,prefix in zip(domains,'nta'):
    dump('data/'+d+'_blind.json',[x for x in items if x['id'][0]==prefix])
