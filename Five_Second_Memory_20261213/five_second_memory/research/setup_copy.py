"""Prepare an empty destination for reproducible runs without stale score caches."""
import sys,shutil,os
from pathlib import Path
base=Path(__file__).resolve().parents[1];dest=Path(sys.argv[1]).resolve()
assert not dest.exists()
dest.mkdir(mode=0o700,parents=True)
for directory in ('','order','packing','neural','transfer','research','tests','plans','assets','transfer/assets','data','neural/dev','scores/retired/v2'):
    d=dest/directory;d.mkdir(parents=True,exist_ok=True)
    for f in (base/directory).glob('*'):
        if not f.is_file():continue
        if directory in ('data','scores/retired/v2') and f.name!='calibration.json':continue
        if directory=='neural/dev' and f.suffix not in ('.npz','.json'):continue
        if directory not in ('assets','transfer/assets','data','scores/retired/v2','neural/dev') and f.suffix not in ('','.txt','.py','.sh','.md','.tsv','.sha256','.cjs'):continue
        if f.name in ('MANIFEST.sha256','HISTORY.txt'):continue
        shutil.copy2(f,d/f.name)
for f in ('logs','neural/logs','packing/logs','transfer/logs','transfer/outputs'):(dest/f).mkdir(parents=True,exist_ok=True)
print('ready',dest)
