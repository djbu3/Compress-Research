from pathlib import Path
import sys
for n in sys.argv[1:]:
    p=Path(f'mid/reviewer_A/{n}.txt')
    data={}
    for line in p.read_text().splitlines():
        if not line.strip():continue
        k,*entries=line.split()
        fs=data.setdefault(k,{})
        for t in entries:
            f,s=t.split(':')
            a=fs.setdefault(int(f),[])
            for alt in s.split(','):
                ids=list(map(int,alt.lstrip('!').split('+')))
                assert len(ids)==len(set(ids))
                canon=('!' if alt.startswith('!') else '')+'+'.join(map(str,sorted(ids)))
                if canon not in a:a.append(canon)
    assert set(data)=={m+d for m in 'ABCDEF' for d in '12'}
    out=[]
    for k,fs in sorted(data.items()):
        for f,a in fs.items():
            for x in a:
                for y in a:
                    if x.startswith('!')==y.startswith('!') and set(x.lstrip('!').split('+')) < set(y.lstrip('!').split('+')):print('Nested',n,k,f,x,y)
        out.append(' '.join([k]+[f"{i}:{','.join(s)}" for i,s in sorted(fs.items())]))
    Path(f'mid/conv-{n}/labels.txt').write_text('\n'.join(out)+'\n')
