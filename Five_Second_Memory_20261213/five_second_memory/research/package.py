"""Build a private local export and verify all entries against an outer manifest."""
import os,hashlib,subprocess
from pathlib import Path
from zipfile import ZipFile,ZIP_STORED,ZIP_DEFLATED
home=Path.home();work=Path.cwd()
root=home/'Private_Research_Build_121'
dest=home/'Five_Second_Memory_20261213.zip'
assert not dest.exists() and (work/'scores/hidden/DONE').exists()
assert 'CLEAN PASS' in Path('logs/clean.log').read_text()
assert not subprocess.check_output(['git','status','--porcelain']).strip()
bundle=root/'experiment-history.bundle'
subprocess.run(['git','bundle','create',str(bundle),'--all'],check=True)
subprocess.run(['git','bundle','verify',str(bundle)],check=True)
def files(path):
    return [p for p in path.rglob('*') if p.is_file() and not set(p.parts)&{'.git','__pycache__'} and p.suffix not in ('.tmp','.pyc')]
paths={'five_second_memory/'+p.relative_to(work).as_posix():p for p in files(work)}
paths.update({p.relative_to(root).as_posix():p for p in files(root)})
paths['locomo_discovery/RESULTS.md']=home/'locomo_discovery/RESULTS.md'
def digest(b):return hashlib.sha256(b).hexdigest()
assert not any(p.is_symlink() for p in paths.values())
manifest=''.join(digest(paths[k].read_bytes())+'  '+k+'\n' for k in sorted(paths)).encode()
prefix='Five_Second_Memory_20261213/'
os.umask(0o077)
with ZipFile(dest,'x',compression=ZIP_DEFLATED,compresslevel=6) as z:
    for k,p in sorted(paths.items()):
        z.write(p,prefix+k,compress_type=ZIP_STORED if p.suffix in ('.gz','.npz','.bundle') else ZIP_DEFLATED)
    z.writestr(prefix+'MANIFEST.sha256',manifest)
with ZipFile(dest) as z:
    assert z.read(prefix+'MANIFEST.sha256')==manifest
    assert len(z.namelist())==len(paths)+1
    for line in manifest.decode().splitlines():
        h,k=line.split('  ',1)
        assert digest(z.read(prefix+k))==h
    print(len(z.infolist()),'verified CRC and SHA256')
for p in [dest,Path('REPORT.html'),Path('LEDGER.csv')]:print(p,p.stat().st_size,digest(p.read_bytes()))
