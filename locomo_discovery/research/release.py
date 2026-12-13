"""Build a private local package. Does not access network or version control."""
from pathlib import Path
import hashlib,zipfile,sys
def payload():
    for f in sorted(Path('.').rglob('*')):
        if not f.is_file() or f.is_symlink():continue
        if any(x.startswith('.') or x in {'external','__pycache__'} for x in f.parts):continue
        if f.parts[0]=='archive.sha256' or f.suffix in ('.tmp','.pyc','.zip'):continue
        # The merged main study links to the identical two partial trace folders.
        if len(f.parts)>2 and f.parts[0]=='tables' and f.parts[1] in {'known_test','generated_test'} and f.parts[2]=='audit':continue
        yield f
def build(target):
    output=Path(target);assert not output.exists(),output
    files=list(payload());manifest=Path('archive.sha256')
    with manifest.open('w') as g:
        for f in files:g.write(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+f.as_posix()+'\n')
    with zipfile.ZipFile(output,'x',allowZip64=True,compresslevel=4,compression=zipfile.ZIP_DEFLATED) as z:
        for f in [manifest]+files:
            z.write(f,'locomo_discovery/'+f.as_posix(),compress_type=zipfile.ZIP_STORED if f.suffix in ('.gz','.npz','.z') else zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(output) as z:
        assert z.testzip() is None
        print('files',len(z.namelist()),'zip bytes',output.stat().st_size)
    print('sha256',hashlib.file_digest(output.open('rb'),'sha256').hexdigest())
if __name__=='__main__':build(sys.argv[1])
