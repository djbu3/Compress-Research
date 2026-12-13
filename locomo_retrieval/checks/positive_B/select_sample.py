"""Display ten fixed positive references and the underlying dialogue evidence per history."""
import hashlib, json, re, sys
from pathlib import Path

def packet(name):
    load = lambda d: json.loads(Path(f'audit/{d}/{name}.json').read_text())
    qas, source = load('benchmark'), load('source')
    refs = {int(k):v for k,v in (row.split(maxsplit=1) for row in Path(f'refs/{name}.txt').read_text().splitlines())}
    assert len(refs) == len(qas) and set(refs) == set(range(len(qas)))
    eligible = sorted((hashlib.sha256(f'17|positive|{name}|{q}'.encode()).hexdigest(), q) for q,ref in refs.items() if ref.split()[0] not in ('X','N'))
    assert all(qas[q]['category']!=5 and refs[q][0].isdigit() for _,q in eligible)
    return eligible, qas, source, refs

def display(n, radius=0, requested=()):
    name = f'conv-{n}'
    eligible, qas, source, refs = packet(name)
    print(name,len(eligible),'eligible')
    for digest,q in eligible[:10]:
        if requested and q not in requested:continue
        item,ref = qas[q], refs[q]
        ids = {('D'+turn.strip('D')) for part in re.split(r' \|\|? ',ref) for turn in part.split()[0].split(',')}
        gold = set(item['evidence'])
        print('\n',q,digest, '\n',item,'\n',ref)
        seen=set()
        for session in source:
            turns=session['turns']
            indexes={i for i,r in enumerate(turns) if r['dia_id'] in ids|gold}
            if not indexes:continue
            print(session['date'])
            for i,r in enumerate(turns):
                k=r['dia_id']
                if any(abs(i-j)<=radius for j in indexes):
                    seen.add(k)
                    print(('*' if k in ids else ' ')+('+' if k in gold else ' '),k,r['speaker'],r['text'])
        assert ids<=seen,ids-seen
        if gold-seen:print('Missing upstream evidence:',gold-seen)

if __name__=='__main__':
    nums = list(map(int,sys.argv[1:]))
    if not nums:
        for n in [42,43,44]:display(n)
    else:display(*nums[:2],requested=nums[2:])
