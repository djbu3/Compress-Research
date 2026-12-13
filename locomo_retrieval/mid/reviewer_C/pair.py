"""Align identical record text, writing separate line numbers for each memory."""
from pathlib import Path
from difflib import SequenceMatcher
import sys, shlex
base=Path(__file__).resolve().parent
with (base/'commands.txt').open('a') as f:print('python3',shlex.join(sys.argv),file=f)
n,letter=sys.argv[1:3]
assert n in ('42','43') and letter in 'ABCDEF'
folder=base.parent/('conv-'+n)
def read(i):
    rows=(folder/f'{letter}{i}.txt').read_text().splitlines()
    assert all(int(row.split(' ')[0])==j for j,row in enumerate(rows,1))
    return [row.split(' ',1)[1] for row in rows]
a,b=read(1),read(2)
lo,hi=(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>3 else (1,10**6)
print(f'{letter}1/{letter}2',len(a),len(b),'lines')
for t,i,j,k,l in SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
    if t=='equal':
        for offset in range(j-i):
            if lo<=i+offset+1<=hi:print(f'{i+offset+1}/{k+offset+1}',a[i+offset])
    else:
        for ix in range(i,j):
            if lo<=ix+1<=hi:print(f'{ix+1}/-',a[ix])
        if lo<=min(i+1,len(a))<=hi:
            for ix in range(k,l):print(f'-/{ix+1}',b[ix])
