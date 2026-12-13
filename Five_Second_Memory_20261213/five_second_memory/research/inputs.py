"""Copy only the prior private subset needed to replay frozen grades."""
from pathlib import Path
import sys,shutil,hashlib
origin=Path.home()/'writer_loss';folder=Path(sys.argv[1]).resolve()
assert not folder.exists();folder.mkdir(parents=True,mode=0o700)
source=origin/'prior/inputs'
for f in [origin/'MANIFEST.sha256',origin/'RESULTS.md',origin/'src/views.py',*(source/'src'/s for s in ['memory.py','common.py','spans.py','judge.py','policies.py','codec.py']),
          *(f for p in ['sources','review','writers2','emb','snap','frozen'] for f in (source/p).rglob('*') if f.is_file()),
          *(f for s in ['traces','out/dense','out/pair'] for f in (origin/s).glob('*/*') if f.is_file() and f.name.split('.')[0] in ('Raw','E0','Atomic'))]:
    assert f.is_file() and not f.is_symlink() and '__pycache__' not in f.parts
    to=folder/f.relative_to(origin)
    to.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(f,to)
    assert to.read_bytes()==f.read_bytes()
print('copied and verified',len(list(folder.rglob('*'))),'entries')
