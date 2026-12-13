from pathlib import Path
def letters(k):
    return ''.join(Path(f'audit/{k}.labels').read_text().split())
def readlab(k):
    if k!='atom':return letters(k)
    a,b=map(letters,['atom','atom_more'])
    assert len(a)==len(b)==21
    return ''.join(a[i:i+3]+b[i:i+3] for i in range(0,21,3))
