"""Pack the complete study with an internal SHA-256 manifest. Model files and temporary caches stay external."""
from pathlib import Path
import zipfile,os,sys,hashlib
root=Path(__file__).resolve().parent
os.chdir(root)
dst=root.parent/'LoCoMo_Retrieval_20261213.zip'
def include(p):
    return (p.is_file() and not p.is_symlink() and not any(i.startswith('.') or i in ('encoder','__pycache__') for i in p.parts)
        and p.name not in ('artifact_hashes.txt','cost_initial.log') and p.suffix not in ('.tmp','.pyc'))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if __name__=='__main__':
    assert Path('verification.log').read_text().rstrip().endswith('PASS')
    files=sorted(p for p in Path('.').rglob('*') if include(p))
    # Retain the source manifest under assets/ as well as the study manifest at top level.
    files.append(Path('assets/artifact_hashes.txt'))
    assert len(files)==len(set(files))
    assert not any(len(str(p))>170 for p in files)
    assert len(files)==len({str(p).lower() for p in files}), 'case-only collision'
    manifest=Path('artifact_hashes.txt')
    manifest.write_text(''.join(f'{digest(f)}  {f}\n' for f in files))
    with zipfile.ZipFile(dst,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        for p in [manifest]+files:
            z.write(p,'locomo_retrieval/'+str(p),compress_type=zipfile.ZIP_STORED if p.suffix in ('.npz','.gz') else zipfile.ZIP_DEFLATED)
    print(dst,len(files)+1,'files',dst.stat().st_size,'bytes',digest(dst),flush=True)
