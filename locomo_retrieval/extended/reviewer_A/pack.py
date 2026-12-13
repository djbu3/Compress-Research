"""Transcribe handwritten spans across reading passes, preserving all alternatives."""
import sys
from pathlib import Path
for c in sys.argv[1:]:
    lines=[]
    for m in "ABCDEF":
        byfact={}
        for term in Path(f'extended/reviewer_A/{c}{m}.txt').read_text().split():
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
        lines.append(' '.join([m]+[f"{k}:{','.join(v)}" for k,v in sorted(byfact.items())]))
    Path(f'extended/conv-{c}/labels.txt').write_text('\n'.join(lines)+'\n')
