from pathlib import Path
import hashlib,zipfile,sys
root=Path.cwd()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def allowed(f):
    return f.is_file() and not f.is_symlink() and '__pycache__' not in f.parts and f.name!='MANIFEST.sha256' and not (f.parts[0]=='resources' and f.suffix in ('.parquet','.jsonl')) and not f.name.endswith(('.tmp','.pyc'))
files=sorted(p for p in Path('.').rglob('*') if allowed(p))
man=Path('MANIFEST.sha256')
man.write_text(''.join(sha(p)+'  '+str(p)+'\n' for p in files))
z=root.parent/'Lifelong_Memory_Math_20261213.zip'
with zipfile.ZipFile(z.with_suffix('.part'),'w',compression=zipfile.ZIP_DEFLATED,compresslevel=2) as f:
    for p in [man]+files:
        c=zipfile.ZIP_STORED if p.suffix in ['.gz','.npz','.z'] else zipfile.ZIP_DEFLATED
        f.write(p,'lifelong_math/'+str(p),compress_type=c)
z.with_suffix('.part').replace(z)
with zipfile.ZipFile(z) as f:
    assert f.testzip() is None and len(f.namelist())==len(files)+1
    assert all(n.startswith('lifelong_math/') and '..' not in Path(n).parts for n in f.namelist())
for name,source in [('',Path('REPORT.html')),('_Explorer',Path('EXPLORER.html'))]:z.with_name(z.stem+name+'.html').write_bytes(source.read_bytes())
for p in sorted(z.parent.glob(z.stem+'*')):
    if p.suffix in ['.zip','.html']:print(sha(p),p.name,p.stat().st_size)
print(len(files),'verified contents')
