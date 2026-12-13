"""Pack the independently transcribed spans, checking nested alternatives."""
from pathlib import Path
import sys
for c in sys.argv[1:]:
    rows=[]
    folder=Path('extra/conv-26_'+c)
    for file in sorted(folder.glob('[A-Z].txt')):
        m=file.stem
        byfact={}
        for term in Path(f'extra/reviewer_A/{c}{m}.txt').read_text().split():
            fid,spans=term.split(':')
            refs=byfact.setdefault(int(fid),[])
            for span in spans.split(','):
                ids=sorted(map(int,span.lstrip('!').split('+')))
                span=('!' if span.startswith('!') else '')+'+'.join(map(str,ids))
                if span not in refs:refs.append(span)
        for f,refs in sorted(byfact.items()):
            for a in refs:
                for b in refs:
                    if a.startswith('!')==b.startswith('!') and set(a.lstrip('!').split('+'))<set(b.lstrip('!').split('+')):
                        print('Review nested spans',c,m,f,a,b)
        rows.append(' '.join([m]+[f"{k}:{','.join(v)}" for k,v in sorted(byfact.items())]))
    (folder/'labels.txt').write_text('\n'.join(rows)+'\n')
