from pathlib import Path
import sys
c=sys.argv[1]
lines={}
for row in Path(f'B/{c}.src').read_text().splitlines():
    i,text=row.split(' ',1);i=int(i)
    assert i not in lines,i
    if text.startswith('='):text=lines[int(text[1:])]
    lines[i]=text
assert set(lines)==set(range(max(lines)+1)),set(range(max(lines)+1))-set(lines)
Path(f'conv-{c}.txt').write_text(''.join(f'{i} {lines[i]}\n' for i in sorted(lines)))
