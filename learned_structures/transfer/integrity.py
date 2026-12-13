"""Reconstruct model inputs and orientation independently from underlying source spans."""
import json
from collections import Counter
from fewrel import C, PIDS, load

def verify():
    docs={name:json.loads((C/(name+'.json')).read_bytes()) for name in ('train_wiki','val_wiki')}
    records=load(names=('Jaan','Bota'))
    status=Counter()
    for r in records:
        src,pid,index=r['key'].split('/')
        row=docs[src][pid][int(index)]
        if pid in ('P22','P25'):
            child,parent=row['h'],row['t']
        else:
            assert pid=='P40'
            child,parent=row['t'],row['h']
        seq=row['tokens'].copy()
        for role,source in [('parent',parent),('child',child)]:
            assert len(source[2])==1
            ix=source[2][0]
            for i in ix:seq[i]=None
            seq[ix[0]]='@'+r[role]
        assert ' '.join(w for w in seq if w is not None)==r['text']
        assert int(child[2][0][0]<parent[2][0][0])==r['child_first']
        status[pid,r['child_first'],r['first']]+=1
    assert all(status[p,y,a]==48 for p in PIDS for y in (0,1) for a in ['Bota','Jaan'])
    print('Source span masking and gold endpoint replay passed',len(records),'texts')
if __name__=='__main__':verify()
