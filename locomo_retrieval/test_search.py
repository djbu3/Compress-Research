"""Independent replay of endpoint bytes and attention budgets, including rank prefixes above 20."""
import numpy as np,collections,sys
from retrieve import unpack,count,BUDGETS,K,search,init,enc
from support import *
from segment import tok
def n(t):return len(tok.encode(t,add_special_tokens=False).ids)
def inspect():
    totals=collections.Counter();t0=timer()
    init()
    for root in sorted(Path('rank').glob('conv-*')):
        c=root.name
        q=read('queries/'+c+'.json')
        parts=read('parts/'+c+'.json');states=read('states/'+c+'.json')
        info=read(root/'manifest.json');cache={}
        assert q==[v['question'] for v in read('audit/benchmark/'+c+'.json')]
        assert len(info['states'])==len(states)
        probes={j:enc([q[j]])[0] for j in sorted({0,8,len(q)-1})}
        for row,entry,state in zip(info['states'],parts['rows'],states,strict=True):
            assert row['key']==entry['key']==state['key']
            assert entry['digest']==sha(state['memory'].encode())==row['digest']
            assert n(state['memory'])==entry['tokens']==row['tokens']
            totals['states']+=1
            if not row['endpoint']:continue
            b=(root/(row['key'].replace('/','-')+'.index')).read_bytes()
            assert sha(b)==row['hash'] and len(b)==row['total_bytes']
            texts,keys=unpack(b)
            assert texts==[parts['records'][i] for i in entry['ids']]
            z=np.load(root/(str(row['index'])+'.npz'))
            order=z['order'];stops=z['stops'];spend=z['spend'];kcost=z['kcost']
            assert len(q)==len(order)
            assert (np.sort(order,axis=1)==np.arange(len(texts))[None,:]).all()
            assert (spend<=np.array(BUDGETS)).all()
            costs=np.array([count(s+'\n') for s in texts])
            for j in probes:
                a,b1,_=search(probes[j],keys,costs)
                assert np.array_equal(a,order[j]) and np.array_equal(b1,stops[j])
            for j,r in enumerate(order):
                acc={}
                for stop,v in zip(list(stops[j])+[min(len(r),k) for k in K],list(spend[j])+list(kcost[j])):
                    if stop not in acc:acc[stop]=n(''.join(texts[i]+'\n' for i in r[:stop]))
                    assert v==acc[stop],(c,entry['key'],j,stop,v,acc[stop])
                    totals['checked_payloads']+=1
                for stop,spent,cap in zip(stops[j],spend[j],BUDGETS):
                    if stop<len(r):assert spent+costs[r[stop]]>cap
            totals['endpoints']+=1
        print(c,totals,round((timer()-t0)*1e-9,2))
    assert totals['states']==1706
    print('PASS')
if __name__=='__main__':inspect()
