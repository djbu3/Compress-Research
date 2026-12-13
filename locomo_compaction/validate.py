from common import *
import sys
from collections import Counter
from optimize import pack
def validate(folder):
    counts=Counter()
    for path in sorted(Path(folder).glob('conv-*/*_*')):
        prev=''
        for k,p in enumerate(sorted(path.glob('*.json')),1):
            d=json.loads(p.read_text()); assert d['session']==k
            assert d['previous_hash']==sha(prev)
            assert d['memory_hash']==sha(d['memory'])
            assert d['tokens']==count(d['memory'])
            assert d['bytes']==len(d['memory'].encode())
            if d['track']=='B':assert d['tokens']<=1000
            cs=d['calls'];audits=[r for r in cs if r['kind']=='audit']
            assert len(audits)<=2 and len(cs)-len(audits)<=2
            assert all(sha(r['prompt'])==r['prompt_sha256'] for r in cs)
            if 'final' in d:
                final=d.get('continuation',d['final'])
                omitted=set(d['facts'])
                for i in final['selected']:
                    c=d['pool'][i]; assert sha(c['text'])==c['hash']
                    if not c['stage']:
                        assert c['text'] in prev.splitlines() and final['edges'][i]==[i]
                    else:
                        assert i in d['audit_ids']
                        g,s,r=d['judgments'][i]
                        assert g=='Y'
                        assert final['edges'][i]==[f for f,x,y in zip(c['claimed'],s,r) if x==y=='Y']
                    omitted.difference_update(final['edges'][i])
                assert omitted==set(final['omitted'])
                assert d['memory'].startswith(pack(d['pool'],final['selected']))
                counts['closed']+=1
            counts['updates']+=1
            counts['calls']+=len(cs);counts['audits']+=len(audits)
            counts['sent']+=sum(not c['shared'] for c in cs)
            counts['errors']+=bool(d['errors'])
            prev=d['memory']
    assert counts['updates']
    print('PASS',folder,counts)
if __name__=='__main__':validate(sys.argv[1])
