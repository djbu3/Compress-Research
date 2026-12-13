import json
from common import *
from construct import *
from optimize import *
s=json.load(open('inputs/conv-41.json'))[0]
try:allowed('',dict(s,qa=[]))
except AssertionError:pass
else:raise RuntimeError("QA leak")
def stub(prompt,limit,kind):
    text={'direct':'{"records":["'+('today '*1500)+'"]}', 'revision':'{', 'joint':'{"atoms":[[2,"John took a trip."],[3,"Maria volunteers."]],"merges":[[[1,2],"John took a trip and Maria volunteers."]]}','audit':'{}'}[kind]
    return dict(kind=kind,error=None,text=text)
for a in ['JS','JG','B1','B2']:
    x=update(a,'B','',s,stub)
    assert x['errors'] and x['tokens']==count(x['memory'])<=1000
    if a.startswith('J'):
        assert not x['final']['selected'] and len(x['final']['omitted'])==2
    if a=='B2':assert len(x['calls'])==2
p={i:dict(text=s,cost=count(s+'\n')) for i,s in enumerate(['17 June A','20 July B','23 August C'])}
e={i:[i] for i in p}
r=solve(p,p,e,10,prices=True)
assert r['omitted'] and r['tokens']<=10 and len(r['selected'])==2
assert solve(p,p,e,10)['selected']==r['selected']
assert not admitted({'a':dict(stage=1,claimed=[1])},{'a':None})
assert not admitted({'a':dict(stage=1,claimed=[1])},{'a':['Y','N','Y']})['a']
assert count('2023-03-01 John: rec\n')>count('rec')
assert sha('not A')!=sha('A')
print('PASS leakage, bounded calls, schema failure, unknown audits, closed pool, omissions, cap, tie replay, serialization, hash.')
