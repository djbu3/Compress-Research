from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED,ZIP_STORED
import hashlib,os
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert Path('logs/compare.log').read_text().startswith('Independent cache replay passed')
files=sorted(p for p in Path('.').rglob('*') if p.is_file() and p.name!='MANIFEST.sha256' and '__pycache__' not in p.parts)
assert not any(p.is_symlink() or p.suffix=='.tmp' for p in files)
index=Path('MANIFEST.sha256')
index.write_text(''.join(digest(p)+'  '+p.as_posix()+'\n' for p in files))
dest=Path.home()/'Learning_Memory_Loss_20261213.zip'
with ZipFile(dest,'x',compression=ZIP_DEFLATED,compresslevel=6) as z:
    for p in files+[index]:
        z.write(p,'writer_loss/'+p.as_posix(),compress_type=ZIP_STORED if p.suffix in ['.npz','.gz'] else ZIP_DEFLATED)
os.chmod(dest,0o600)
with ZipFile(dest) as z:
    assert z.testzip() is None
    for p in files+[index]:
        assert hashlib.sha256(z.read('writer_loss/'+p.as_posix())).hexdigest()==digest(p)
    print(len(z.infolist()),'entries verified')
print(dest,dest.stat().st_size,digest(dest))
print('report',digest(Path('REPORT.html')))
